import os
from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    PROJECT_NAME: str = "The Gatekeeper"
    API_V1_STR: str = "/v1"
    
    # Thresholds
    THRESH_NSFW_BLOCK: float = 0.85
    THRESH_TOXIC_BLOCK: float = 0.90
    THRESH_TOXIC_FLAG: float = 0.70
    
    # Validation
    MAX_TEXT_LENGTH: int = 1000
    MAX_IMAGE_SIZE_BYTES: int = 5 * 1024 * 1024  # 5MB
    IMAGE_DOWNLOAD_TIMEOUT_SEC: int = 3
    
    # Models (paths inside container or local)
    MODEL_PATH: str = "models"
    
    class Config:
        case_sensitive = True

settings = Settings()
