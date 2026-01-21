from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.api.endpoints import router as api_router
from app.config import settings
import logging

# Setup Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("gatekeeper")

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting up Gatekeeper Service...")
    
    # Load Models
    from app.engines import text_engine, image_engine
    logger.info("Loading Text Engine Models...")
    text_engine.load_models()
    
    logger.info("Loading Image Engine Models...")
    image_engine.load_models()
    
    logger.info("Startup complete.")
    yield
    logger.info("Shutting down...")

app = FastAPI(
    title=settings.PROJECT_NAME,
    lifespan=lifespan,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/health")
def health_check():
    return {"status": "ok"}
