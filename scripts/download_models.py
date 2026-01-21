import os
import httpx
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("downloader")

DEST_DIR = "models"
MODELS = {
    "text_model.onnx": "https://huggingface.co/protectai/unbiased-toxic-roberta-onnx/resolve/main/model.onnx",
    "text_tokenizer.json": "https://huggingface.co/protectai/unbiased-toxic-roberta-onnx/resolve/main/tokenizer.json",
    "nsfw_model.onnx": "https://huggingface.co/onnx-community/nsfw-image-detector-ONNX/resolve/main/onnx/model_quantized.onnx"
}

def download_file(url: str, dest_path: str):
    logger.info(f"Downloading {url} to {dest_path}...")
    try:
        with httpx.stream("GET", url, follow_redirects=True) as response:
            response.raise_for_status()
            with open(dest_path, "wb") as f:
                for chunk in response.iter_bytes():
                    f.write(chunk)
        logger.info(f"✓ Downloaded {dest_path}")
    except Exception as e:
        logger.error(f"Failed to download {url}: {e}")

def main():
    if not os.path.exists(DEST_DIR):
        os.makedirs(DEST_DIR)
        
    for filename, url in MODELS.items():
        dest_path = os.path.join(DEST_DIR, filename)
        if os.path.exists(dest_path):
            logger.info(f"File {filename} already exists. Skipping.")
            continue
        download_file(url, dest_path)
    
    logger.info("\nDownload complete! You can now run the service with ML features enabled (if environment supports ONNX).")

if __name__ == "__main__":
    main()
