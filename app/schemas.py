from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, List, Dict
from enum import Enum

class Verdict(str, Enum):
    CLEAN = "CLEAN"
    FLAG = "FLAG"
    BLOCK = "BLOCK"

class ModerationRequest(BaseModel):
    text: Optional[str] = Field(None, max_length=1000, description="User bio or message content")
    image_url: Optional[HttpUrl] = Field(None, description="Publicly accessible URL of the image")
    user_id: Optional[str] = Field(None, description="User ID for tracing")
    request_id: Optional[str] = Field(None, description="Request ID for tracing")

class ModerationResponse(BaseModel):
    verdict: Verdict
    confidence: float = Field(..., ge=0.0, le=1.0)
    reasons: List[str] = []
    scores: Dict[str, float] = {}
    execution_time_ms: float
