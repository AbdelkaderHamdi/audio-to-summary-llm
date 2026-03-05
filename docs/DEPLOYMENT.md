# Deployment Guide

## 📋 Table of Contents

1. [Local Development](#local-development)
2. [Docker Deployment](#docker-deployment)
3. [Cloud Deployment](#cloud-deployment)
4. [API Server](#api-server)
5. [Batch Processing](#batch-processing)
6. [Monitoring & Logging](#monitoring--logging)
7. [Performance Optimization](#performance-optimization)

---

## Local Development

### Prerequisites
- Python 3.10+
- CUDA 11.8+ (for GPU support, optional)
- FFmpeg (for audio processing)

### Setup

```bash
# Clone repository
git clone <repo_url>
cd ai-meeting-assistant

# Run setup script
make setup

# Verify installation
python -c "import torch; print(torch.cuda.is_available())"
```

### Running Locally

**Option 1: Jupyter Notebook**
```bash
jupyter notebook Smart_Meeting_Assistant.ipynb
```

**Option 2: API Server**
```bash
make run-api
# Access at http://localhost:8000
# API docs at http://localhost:8000/docs
```

**Option 3: Batch Processing**
```bash
# Single process
python scripts/batch_process.py --input data/input --output data/output

# Multi-threaded
python scripts/batch_process.py --workers 4 --device cuda
```

---

## Docker Deployment

### Build Image

```bash
# With Makefile
make docker-build

# Manual
docker build -f docker/Dockerfile -t ai-meeting-assistant:latest .
```

### Run Container

```bash
# With compose
make docker-up

# Manual
docker run -d \
  -p 8000:8000 \
  -v ./data/input:/app/data/input \
  -v ./data/output:/app/data/output \
  --gpus all \
  ai-meeting-assistant:latest
```

### Docker Compose

```bash
# Start all services
docker-compose -f docker/docker-compose.yml up -d

# View logs
docker-compose logs -f

# Stop all services
docker-compose down
```

### Verify Deployment

```bash
# Health check
curl http://localhost:8000/health

# API documentation
open http://localhost:8000/docs
```

---

## Cloud Deployment

### AWS EC2

**1. Launch Instance**
```bash
# Ubuntu 22.04 LTS
# Instance type: p3.2xlarge (NVIDIA V100 GPU)
# Storage: 100GB EBS
```

**2. Install Dependencies**
```bash
# Update system
sudo apt-get update && sudo apt-get upgrade -y

# Install CUDA
sudo apt-get install -y nvidia-cuda-toolkit

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install NVIDIA Container Toolkit
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | \
  sudo tee /etc/apt/sources.list.d/nvidia-docker.list
sudo apt-get update && sudo apt-get install -y nvidia-docker2
```

**3. Deploy Application**
```bash
git clone <repo_url>
cd ai-meeting-assistant

# Configure .env
cp .env.example .env
# Edit .env with your settings

# Start with Docker Compose
docker-compose up -d
```

### Google Cloud Run

**1. Create Cloud Run Service**
```bash
# Build and push to Container Registry
gcloud builds submit --tag gcr.io/PROJECT_ID/ai-meeting-assistant

# Deploy to Cloud Run
gcloud run deploy ai-meeting-assistant \
  --image gcr.io/PROJECT_ID/ai-meeting-assistant \
  --memory 16Gi \
  --timeout 3600 \
  --allow-unauthenticated
```

### Azure Container Instances

```bash
# Build image
az acr build --registry myregistry \
  --image ai-meeting-assistant:latest .

# Deploy container
az container create \
  --resource-group mygroup \
  --name ai-assistant \
  --image myregistry.azurecr.io/ai-meeting-assistant:latest \
  --cpu 4 \
  --memory 16 \
  --ports 8000 \
  --environment-variables \
    MODEL_WHISPER_DEVICE=cpu
```

---

## API Server

### Start Server

```bash
# Development (with auto-reload)
uvicorn src.api.main:app --reload

# Production
gunicorn -w 4 -k uvicorn.workers.UvicornWorker src.api.main:app
```

### API Endpoints

```
GET  /health              - Health check
POST /transcribe          - Transcribe audio
POST /summarize           - Summarize text
POST /process             - Full pipeline
GET  /docs                - API documentation
GET  /redoc               - Alternative API docs
```

### Example Requests

**Transcribe Audio**
```bash
curl -X POST "http://localhost:8000/transcribe" \
  -F "file=@audio.mp3" \
  -H "Content-Type: multipart/form-data"
```

**Summarize Text**
```bash
curl -X POST "http://localhost:8000/summarize" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Long text here...",
    "max_length": 150,
    "min_length": 50
  }'
```

**Full Pipeline**
```bash
curl -X POST "http://localhost:8000/process" \
  -F "file=@audio.mp3" \
  -H "Content-Type: multipart/form-data"
```

---

## Batch Processing

### Configuration

Create `batch_config.yaml`:
```yaml
input_dir: data/input
output_dir: data/output
max_workers: 4
device: cuda
save_results: true
```

### Run Batch Job

```bash
# Basic
python scripts/batch_process.py

# With options
python scripts/batch_process.py \
  --input /path/to/audio \
  --output /path/to/output \
  --workers 4 \
  --device cuda \
  --log-level INFO
```

### Monitoring Progress

```bash
# Watch logs
tail -f logs/app.log | grep "Processing"

# Count completed files
ls data/output/*.json | wc -l
```

---

## Monitoring & Logging

### Logging Configuration

Edit `src/config/settings.py`:
```python
logging:
  level: "INFO"           # DEBUG, INFO, WARNING, ERROR
  format: "json"          # json or text
  log_file: "logs/app.log"
```

### View Logs

```bash
# Real-time
tail -f logs/app.log

# Structured JSON logs
cat logs/app.log | jq '.level'

# Filter by level
cat logs/app.log | jq 'select(.level=="ERROR")'
```

### Prometheus Metrics

```bash
# Add Prometheus exporter
pip install prometheus-client

# Metrics endpoint
curl http://localhost:8000/metrics
```

### Health Monitoring

```bash
# Script to check health
#!/bin/bash
while true; do
  curl -s http://localhost:8000/health | jq '.status'
  sleep 30
done
```

---

## Performance Optimization

### Model Optimization

**1. Quantization**
```python
# In src/models/llama_model.py
self.model = AutoModelForCausalLM.from_pretrained(
    model_name,
    load_in_8bit=True,  # 8-bit quantization
    device_map="auto"
)
```

**2. Smaller Models**
```python
# Use smaller models for faster inference
whisper_model = "tiny"           # ~39M params
bart_model = "facebook/bart-base"  # Smaller than CNN
llama_model = "meta-llama/Llama-2-7b"  # vs 13B
```

### Hardware Optimization

| Setting | GPU (V100) | GPU (A100) | CPU |
|---------|-----------|-----------|-----|
| Whisper | 2 sec     | 1.5 sec   | 30 sec |
| BART    | 1.5 sec   | 0.8 sec   | 15 sec |
| Llama   | 3 sec     | 1.5 sec   | 45 sec |

**Recommended Setup:**
- **Development**: CPU or T4 GPU
- **Production**: A100 GPU or better
- **Cost-effective**: V100 or RTX 3090

### Load Balancing

```yaml
# docker-compose.yml with load balancing
api-1:
  image: ai-meeting-assistant:latest
  ports:
    - "8001:8000"

api-2:
  image: ai-meeting-assistant:latest
  ports:
    - "8002:8000"

nginx:
  image: nginx:latest
  ports:
    - "80:80"
  volumes:
    - ./nginx.conf:/etc/nginx/nginx.conf
```

### Caching Strategy

```python
# Cache models in memory
from functools import lru_cache

@lru_cache(maxsize=1)
def get_pipeline():
    return PipelineOrchestrator(device="cuda")
```

---

## Troubleshooting

### GPU Memory Issues

```python
# Clear cache
import torch
torch.cuda.empty_cache()

# Use smaller model or batch size
PROCESSING_BATCH_SIZE=1
```

### Slow Transcription

```bash
# Use smaller Whisper model
MODEL_WHISPER_MODEL=tiny  # Instead of 'base'
```

### API Timeout

```bash
# Increase timeout
API_TIMEOUT=3600  # 1 hour

# Or use background tasks
# See src/api/main.py /process endpoint
```

### Out of Disk Space

```bash
# Clear cache
make clean-models

# Monitor disk
du -sh data/ .cache/
```

---

## Security

### Secure API

```python
# Add authentication
from fastapi.security import HTTPBearer

security = HTTPBearer()

@app.post("/process")
async def process_audio(file: UploadFile, credentials: HTTPAuthCredentials = Depends(security)):
    # Validate token
    ...
```

### Environment Secrets

```bash
# Use .env for secrets (never commit)
echo ".env" >> .gitignore

# In production, use secret manager
AWS Secrets Manager
Google Secret Manager
Azure Key Vault
```

---

## Production Checklist

- [ ] Update .env with production settings
- [ ] Set `API_DEBUG=false`
- [ ] Configure logging to file
- [ ] Set up monitoring/alerting
- [ ] Configure database for results storage
- [ ] Set up backup strategy for outputs
- [ ] Add authentication to API
- [ ] Use HTTPS/TLS
- [ ] Set up rate limiting
- [ ] Run security scan
- [ ] Load test the API
- [ ] Document runbooks
- [ ] Set up auto-scaling
- [ ] Configure log rotation
