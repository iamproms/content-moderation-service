import io
import httpx
import asyncio
from PIL import Image
from app.config import settings
from app.core.logging import logger

async def download_image(url: str) -> Image.Image:
    """
    Download image from URL with timeout and size check.
    Raises exception on failure.
    """
    try:
        async with httpx.AsyncClient(timeout=settings.IMAGE_DOWNLOAD_TIMEOUT_SEC, follow_redirects=True) as client:
            response = await client.get(str(url))
            if response.status_code != 200:
                raise ValueError(f"Failed to download image: {response.status_code}")
                
            content = response.content
            if len(content) > settings.MAX_IMAGE_SIZE_BYTES:
                raise ValueError("Image too large")
                
            return Image.open(io.BytesIO(content))
    except httpx.RequestError as e:
        raise ValueError(f"Download invalid: {str(e)}")

def preprocess_image(image: Image.Image) -> Image.Image:
    """
    Convert to RGB and resize for model inference.
    """
    if image.mode != "RGB":
        image = image.convert("RGB")
        
    # Resize to standard size (e.g. 224x224) 
    # Note: Different models might need different sizes, but 224 is standard for MobileNet
    image = image.resize((224, 224), Image.BILINEAR)
    return image
