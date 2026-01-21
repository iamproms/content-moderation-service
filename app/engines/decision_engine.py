from typing import List, Dict, Tuple
from app.config import settings
from app.schemas import Verdict

class DecisionEngine:
    @staticmethod
    def decide(
        text_reasons: List[str], 
        toxicity_score: float, 
        nsfw_score: float,
        ocr_text: str = ""
    ) -> Tuple[Verdict, List[str]]:
        
        reasons = []
        verdict = Verdict.CLEAN
        
        # 1. Text Rules (Instant Block)
        if text_reasons:
            reasons.extend(text_reasons)
            return Verdict.BLOCK, reasons
            
        # 2. NSFW Check (Instant Block)
        if nsfw_score > settings.THRESH_NSFW_BLOCK:
            reasons.append("nsfw_detected")
            return Verdict.BLOCK, reasons
            
        # 3. Toxicity Check (Block or Flag)
        if toxicity_score > settings.THRESH_TOXIC_BLOCK:
            reasons.append("toxic_high_confidence")
            return Verdict.BLOCK, reasons
        elif toxicity_score > settings.THRESH_TOXIC_FLAG:
            reasons.append("toxic_review_needed")
            verdict = Verdict.FLAG
            
        # 4. OCR / Incentive Check (Not fully implemented in prompt rules, but Logic goes here)
        # e.g., if "cashapp" in ocr_text -> Block
        
        return verdict, reasons
