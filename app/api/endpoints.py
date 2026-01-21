import time
import asyncio
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from app.schemas import ModerationRequest, ModerationResponse, Verdict
from app.api import deps
from app.core import security
from app.utils import image_processing
import io
from PIL import Image
from app.engines.text_engine import TextEngine
from app.engines.image_engine import ImageEngine
from app.engines.decision_engine import DecisionEngine
from app.core.logging import logger

router = APIRouter()

@router.post("/moderate", response_model=ModerationResponse)
async def moderate_content(
    request: ModerationRequest,
    text_engine: TextEngine = Depends(deps.get_text_engine),
    image_engine: ImageEngine = Depends(deps.get_image_engine),
    decision_engine: DecisionEngine = Depends(deps.get_decision_engine)
):
    start_time = time.perf_counter()
    request_id = request.request_id or "unknown"
    
    # Inputs
    text_input = security.sanitize_text(request.text) if request.text else ""
    image_url = str(request.image_url) if request.image_url else None
    
    # Validate Inputs
    if not text_input and not image_url:
        raise HTTPException(status_code=400, detail="Either text or image_url must be provided")

    # Initialize results
    text_reasons = []
    toxicity_score = 0.0
    nsfw_score = 0.0
    ocr_text = ""
    
    try:
        # Parallel Execution if both exist
        tasks = []
        
        # Text Task
        async def process_text():
            nonlocal text_reasons, toxicity_score
            if text_input:
                # 1. Rules
                text_reasons.extend(text_engine.check_rules(text_input))
                # 2. Model
                toxicity_score = text_engine.predict_toxicity(text_input)
        
        # Image Task
        async def process_image():
            nonlocal nsfw_score, ocr_text
            if image_url:
                if not security.validate_image_url(image_url):
                    # Fail securely if URL is suspicious
                    raise ValueError("Invalid or restricted Image URL")
                    
                # Download
                img = await image_processing.download_image(image_url)
                
                # Predict NSFW
                processed_img = image_processing.preprocess_image(img)
                nsfw_score = image_engine.predict_nsfw(processed_img)
                
                # OCR (Placeholder)
                ocr_text = image_engine.extract_text(img)
                
                # Check OCR text against scam rules
                ocr_reasons = text_engine.check_rules(ocr_text)
                if ocr_reasons:
                    text_reasons.extend(["ocr_" + r for r in ocr_reasons])

        # Run concurrently
        await asyncio.gather(process_text(), process_image())
        
        # Decision
        verdict, reasons = decision_engine.decide(
            text_reasons=text_reasons,
            toxicity_score=toxicity_score,
            nsfw_score=nsfw_score,
            ocr_text=ocr_text
        )
        
    except asyncio.TimeoutError:
        logger.error(f"Timeout processing request {request_id}")
        return ModerationResponse(
            verdict=Verdict.FLAG,
            confidence=0.0,
            reasons=["timeout_safeguard"],
            scores={},
            execution_time_ms=(time.perf_counter() - start_time) * 1000
        )
    except Exception as e:
        logger.error(f"Error processing request {request_id}: {str(e)}")
        # Fail safe
        return ModerationResponse(
            verdict=Verdict.FLAG,
            confidence=0.0,
            reasons=["processing_error"],
            scores={},
            execution_time_ms=(time.perf_counter() - start_time) * 1000
        )

    execution_time = (time.perf_counter() - start_time) * 1000
    
    # Log Result
    logger.info(f"ReqID: {request_id} | Verdict: {verdict} | Time: {execution_time:.2f}ms")
    
    return ModerationResponse(
        verdict=verdict,
        confidence=1.0, # Simplified for now
        reasons=reasons,
        scores={
            "toxicity": toxicity_score,
            "nsfw": nsfw_score
        },
        execution_time_ms=round(execution_time, 2)
    )

@router.post("/moderate/file", response_model=ModerationResponse)
async def moderate_file(
    file: UploadFile = File(...),
    text: str = "",
    text_engine: TextEngine = Depends(deps.get_text_engine),
    image_engine: ImageEngine = Depends(deps.get_image_engine),
    decision_engine: DecisionEngine = Depends(deps.get_decision_engine)
):
    start_time = time.perf_counter()
    request_id = "file_upload"
    
    # Inputs
    text_input = security.sanitize_text(text)
    
    # Initialize results
    text_reasons = []
    toxicity_score = 0.0
    nsfw_score = 0.0
    ocr_text = ""
    verdict = Verdict.CLEAN
    reasons = []
    
    try:
        # 1. Process Text (if provided)
        if text_input:
            text_reasons.extend(text_engine.check_rules(text_input))
            toxicity_score = text_engine.predict_toxicity(text_input)
            
        # 2. Process Image
        content = await file.read()
        if len(content) > 10 * 1024 * 1024: # 10MB limit for uploads
             raise HTTPException(status_code=400, detail="File too large")
             
        try:
            img = Image.open(io.BytesIO(content))
            processed_img = image_processing.preprocess_image(img)
            nsfw_score = image_engine.predict_nsfw(processed_img)
            
            # OCR logic would go here
            # ocr_text = image_engine.extract_text(img)
        except Exception as e:
            logger.error(f"Image processing failed: {e}")
            raise HTTPException(status_code=400, detail="Invalid image file")

        # 3. Decision
        verdict, reasons = decision_engine.decide(
            text_reasons=text_reasons,
            toxicity_score=toxicity_score,
            nsfw_score=nsfw_score,
            ocr_text=ocr_text
        )

    except HTTPException as he:
        raise he
    except Exception as e:
        logger.error(f"Error processing file request: {str(e)}")
        return ModerationResponse(
            verdict=Verdict.FLAG,
            confidence=0.0,
            reasons=["processing_error"],
            scores={},
            execution_time_ms=(time.perf_counter() - start_time) * 1000
        )

    execution_time = (time.perf_counter() - start_time) * 1000
    
    logger.info(f"ReqID: {request_id} | Verdict: {verdict} | Time: {execution_time:.2f}ms")
    
    return ModerationResponse(
        verdict=verdict,
        confidence=1.0,
        reasons=reasons,
        scores={
            "toxicity": toxicity_score,
            "nsfw": nsfw_score
        },
        execution_time_ms=round(execution_time, 2)
    )
