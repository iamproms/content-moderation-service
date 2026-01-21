# The Gatekeeper: Content Moderation Microservice

A fast, privacy-focused content moderation service offering text usage analysis and image safety checks.

## Architecture
- **Framework**: FastAPI (Async)
- **ML Engine**: ONNX Runtime (CPU optimized)
- **Deployment**: Docker container

## Setup & Run

### 1. Local Development
```bash
# Create virtual env
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Install deps
pip install -r requirements.txt

# Run
uvicorn app.main:app --reload
```

### 2. Docker
```bash
docker build -t gatekeeper-service .
docker run -p 8000:8000 --env-file .env gatekeeper-service
```

## API Usage

### Endpoint: `POST /v1/moderate`

**Headers**: `Content-Type: application/json`

**Payload**:
```json
{
  "text": "Check out my bio!",
  "image_url": "https://example.com/image.jpg",
  "request_id": "req_123"
}
```

**Response**:
```json
{
  "verdict": "CLEAN",
  "confidence": 1.0,
  "reasons": [],
  "scores": {
    "toxicity": 0.0,
    "nsfw": 0.0
  },
  "execution_time_ms": 150.5
}
```

## Configuration
Env vars in `.env` or Docker env:
- `THRESH_NSFW_BLOCK`: Default 0.85
- `THRESH_TOXIC_BLOCK`: Default 0.90
- `MAX_TEXT_LENGTH`: Default 1000

## Models
To enable ML features (NSFW detection & Toxicity analysis), you need to download the models.

**Option 1: Automatic Download**
Run the helper script:
```bash
python scripts/download_models.py
```

**Option 2: Manual Download**
Place these files in the `models/` directory:
- `text_model.onnx`: [Download from HuggingFace](https://huggingface.co/protectai/unbiased-toxic-roberta-onnx/resolve/main/model.onnx)
- `text_tokenizer.json`: [Download from HuggingFace](https://huggingface.co/protectai/unbiased-toxic-roberta-onnx/resolve/main/tokenizer.json)
- `nsfw_model.onnx`: [Download from HuggingFace](https://huggingface.co/onnx-community/nsfw-image-detector-ONNX/resolve/main/model_quantized.onnx)

If models are missing, the service starts in **Rules-Only Mode**.
