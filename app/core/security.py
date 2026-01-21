import re
import socket
from urllib.parse import urlparse
from app.config import settings

def sanitize_text(text: str) -> str:
    """
    Truncate and clean text input.
    """
    if not text:
        return ""
    # Truncate to max length
    text = text[:settings.MAX_TEXT_LENGTH]
    # Remove null bytes
    text = text.replace("\0", "")
    return text.strip()

def validate_image_url(url: str) -> bool:
    """
    Prevent SSRF by blocking private IP ranges.
    Returns True if safe, False otherwise.
    """
    try:
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https"):
            return False
            
        hostname = parsed.hostname
        if not hostname:
            return False
            
        # Resolve IP
        ip = socket.gethostbyname(hostname)
        
        # Simple private IP check (could be more robust with ipaddress module)
        # 127.0.0.0/8, 10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16
        if ip.startswith("127.") or ip.startswith("10."):
            return False
        if ip.startswith("192.168."):
            return False
        if ip.startswith("172."):
            # Check range 16-31
            parts = ip.split(".")
            if 16 <= int(parts[1]) <= 31:
                return False
                
        return True
    except Exception:
        return False
