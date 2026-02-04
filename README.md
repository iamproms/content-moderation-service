# Content Moderation Service

A fast, privacy-focused content moderation microservice offering text toxicity analysis and NSFW image detection using ONNX-optimized ML models.

## 🚀 Features

- **Text Moderation**: Toxicity detection using transformer models
- **Image Moderation**: NSFW content detection with deep learning
- **OCR Support**: Extract and analyze text from images
- **Rule-Based Filtering**: Pattern matching for common scam/spam indicators
- **Async Processing**: Concurrent text and image analysis
- **Privacy-First**: All processing happens locally, no external API calls
- **Production Ready**: Docker support, health checks, and comprehensive logging

## 📋 Table of Contents

- [Architecture](#architecture)
- [Quick Start](#quick-start)
- [API Documentation](#api-documentation)
- [Configuration](#configuration)
- [Model Setup](#model-setup)
- [Development](#development)
- [Testing](#testing)
- [Deployment](#deployment)

## 🏗️ Architecture

- **Framework**: FastAPI (Async)
- **ML Runtime**: ONNX Runtime (CPU optimized)
- **Image Processing**: Pillow + NumPy
- **Deployment**: Docker container
- **Python**: 3.10+

### Project Structure

```
.
├── app/
│   ├── api/              # API endpoints and dependencies
│   ├── core/             # Security, logging utilities
│   ├── engines/          # ML inference engines
│   │   ├── text_engine.py      # Toxicity detection
│   │   ├── image_engine.py     # NSFW detection
│   │   └── decision_engine.py  # Verdict logic
│   ├── utils/            # Image processing helpers
│   ├── config.py         # Configuration settings
│   ├── schemas.py        # Pydantic models
│   └── main.py           # Application entry point
├── models/               # ONNX model files (gitignored)
├── scripts/              # Helper scripts
├── tests/                # Unit tests
├── Dockerfile
└── requirements.txt
```

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- pip
- (Optional) Docker

### Local Development

1. **Clone the repository**
   ```bash
   git clone https://github.com/iamproms/content-moderation-service.git
   cd content-moderation-service
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Download ML models** (see [Model Setup](#model-setup))
   ```bash
   python scripts/download_models.py
   ```

5. **Run the service**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

6. **Access the API**
   - API: http://localhost:8000
   - Interactive docs: http://localhost:8000/v1/docs
   - Health check: http://localhost:8000/health

### Docker Deployment

```bash
# Build the image
docker build -t content-moderation-service .

# Run the container
docker run -p 8000:8000 --env-file .env content-moderation-service
```

## 📚 API Documentation

### Base URL
```
http://localhost:8000/v1
```

### Endpoints

#### 1. Moderate Content (URL-based)

**POST** `/v1/moderate`

Analyze text and/or images from URLs.

**Request Body:**
```json
{
  "text": "Check out my bio!",
  "image_url": "https://example.com/image.jpg",
  "request_id": "req_123"
}
```

**Response:**
```json
{
  "verdict": "CLEAN",
  "confidence": 1.0,
  "reasons": [],
  "scores": {
    "toxicity": 0.02,
    "nsfw": 0.01
  },
  "execution_time_ms": 150.5
}
```

**Verdict Types:**
- `CLEAN`: Content passed all checks
- `FLAG`: Content flagged for review
- `BLOCK`: Content should be blocked

#### 2. Moderate File Upload

**POST** `/v1/moderate/file`

Upload and analyze image files directly.

**Form Data:**
- `file`: Image file (multipart/form-data)
- `text`: Optional text to analyze (string)

**Response:** Same as `/moderate` endpoint

#### 3. Health Check

**GET** `/health`

Check service status.

**Response:**
```json
{
  "status": "ok"
}
```

### Example Usage

**cURL:**
```bash
curl -X POST "http://localhost:8000/v1/moderate" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Hello world!",
    "image_url": "https://example.com/photo.jpg",
    "request_id": "test_001"
  }'
```

**Python:**
```python
import requests

response = requests.post(
    "http://localhost:8000/v1/moderate",
    json={
        "text": "Sample text",
        "image_url": "https://example.com/image.jpg",
        "request_id": "req_001"
    }
)

result = response.json()
print(f"Verdict: {result['verdict']}")
print(f"Scores: {result['scores']}")
```

**JavaScript:**
```javascript
const response = await fetch('http://localhost:8000/v1/moderate', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    text: 'Sample text',
    image_url: 'https://example.com/image.jpg',
    request_id: 'req_001'
  })
});

const result = await response.json();
console.log('Verdict:', result.verdict);
```

## ⚙️ Configuration

Configuration is managed through environment variables. Create a `.env` file in the project root:

```env
# Moderation Thresholds
THRESH_NSFW_BLOCK=0.85        # NSFW score threshold (0.0-1.0)
THRESH_TOXIC_BLOCK=0.90       # Toxicity block threshold
THRESH_TOXIC_FLAG=0.70        # Toxicity flag threshold

# Validation Limits
MAX_TEXT_LENGTH=1000          # Maximum text length in characters
MAX_IMAGE_SIZE_BYTES=5242880  # Max image size (5MB)
IMAGE_DOWNLOAD_TIMEOUT_SEC=3  # Image download timeout

# Model Configuration
MODEL_PATH=models             # Directory containing ONNX models
```

### Configuration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `THRESH_NSFW_BLOCK` | 0.85 | NSFW confidence threshold for blocking |
| `THRESH_TOXIC_BLOCK` | 0.90 | Toxicity threshold for blocking |
| `THRESH_TOXIC_FLAG` | 0.70 | Toxicity threshold for flagging |
| `MAX_TEXT_LENGTH` | 1000 | Maximum text length to process |
| `MAX_IMAGE_SIZE_BYTES` | 5MB | Maximum image file size |
| `IMAGE_DOWNLOAD_TIMEOUT_SEC` | 3 | Timeout for downloading images |

## 🤖 Model Setup

The service uses ONNX-optimized models for fast CPU inference. Models are **not** included in the repository due to size.

### Option 1: Automatic Download (Recommended)

Run the helper script to download all required models:

```bash
python scripts/download_models.py
```

This will download:
- Text toxicity model (~500MB)
- Text tokenizer configuration
- NSFW image detection model (~100MB)

### Option 2: Manual Download

Download and place these files in the `models/` directory:

1. **Text Toxicity Model**
   - File: `text_model.onnx`
   - Source: [HuggingFace - unbiased-toxic-roberta-onnx](https://huggingface.co/protectai/unbiased-toxic-roberta-onnx/resolve/main/model.onnx)

2. **Text Tokenizer**
   - File: `text_tokenizer.json`
   - Source: [HuggingFace - tokenizer.json](https://huggingface.co/protectai/unbiased-toxic-roberta-onnx/resolve/main/tokenizer.json)

3. **NSFW Image Model**
   - File: `nsfw_model.onnx`
   - Source: [HuggingFace - nsfw-image-detector](https://huggingface.co/onnx-community/nsfw-image-detector-ONNX/resolve/main/model_quantized.onnx)

### Fallback Mode

If models are not found, the service starts in **Rules-Only Mode**:
- Text moderation uses pattern matching only
- Image moderation is disabled
- Service remains functional with reduced capabilities

## 🛠️ Development

### Running Tests

```bash
# Install dev dependencies
pip install pytest pytest-asyncio httpx

# Run all tests
pytest

# Run with coverage
pytest --cov=app tests/

# Run specific test file
pytest tests/test_api.py
```

### Code Quality

```bash
# Format code
black app/ tests/

# Lint
flake8 app/ tests/

# Type checking
mypy app/
```

### Project Dependencies

Key dependencies:
- `fastapi` - Web framework
- `uvicorn` - ASGI server
- `onnxruntime` - ML inference
- `pillow` - Image processing
- `numpy` - Numerical operations
- `pydantic` - Data validation
- `httpx` - Async HTTP client

## 🐳 Deployment

### Docker

The included `Dockerfile` creates a production-ready container:

```bash
# Build
docker build -t content-moderation-service:latest .

# Run
docker run -d \
  -p 8000:8000 \
  --name moderation-service \
  -e THRESH_NSFW_BLOCK=0.85 \
  -e THRESH_TOXIC_BLOCK=0.90 \
  content-moderation-service:latest
```

### Docker Compose

```yaml
version: '3.8'
services:
  moderation:
    build: .
    ports:
      - "8000:8000"
    environment:
      - THRESH_NSFW_BLOCK=0.85
      - THRESH_TOXIC_BLOCK=0.90
    volumes:
      - ./models:/app/models
    restart: unless-stopped
```

### Production Considerations

- **Resource Limits**: Set appropriate CPU/memory limits
- **Logging**: Configure structured logging for production
- **Monitoring**: Add health check endpoints to your orchestrator
- **Scaling**: Service is stateless and can be horizontally scaled
- **Security**: Run container as non-root user (already configured in Dockerfile)

## 📝 License

This project is available for personal and commercial use.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📧 Contact

For questions or support, please open an issue on GitHub.

---

**Built with ❤️ using FastAPI and ONNX Runtime**
