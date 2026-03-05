# Architecture Summary & Quick Reference

## 🎯 Project Overview

**Multi-layer AI Pipeline for Meeting Processing**

```
Audio File
    ↓
[Transcription] (Whisper) → Text
    ↓
[Summarization] (BART) → Summary
    ↓
[Insight Generation] (Llama 3.2) → Insights
    ↓
Output Files + API Response
```

---

## 🏛️ Architectural Layers

### 1️⃣ **Models Layer** (LLM Wrappers)
- **Purpose**: Encapsulate model implementations
- **Benefits**: Easy swapping, consistent interface
- **Files**: `base_model.py`, `whisper_model.py`, `bart_model.py`, `llama_model.py`

```python
# Usage
from src.models.whisper_model import WhisperModel
model = WhisperModel(device="cuda")
transcript = model("audio.mp3")
```

---

### 2️⃣ **Chains Layer** (LangChain Orchestration)
- **Purpose**: Compose models with prompts and error handling
- **Benefits**: Reusable chains, prompt engineering, streaming support
- **Files**: `base_chain.py`, `*_chain.py`, `pipeline_chain.py`

```python
# Usage (future implementation)
from src.chains.pipeline_chain import PipelineChain
chain = PipelineChain()
result = chain.invoke({"audio": "audio.mp3"})
```

---

### 3️⃣ **Services Layer** (Business Logic)
- **Purpose**: High-level workflows, coordination
- **Benefits**: Testability, reusability, separation of concerns
- **Main File**: `pipeline_orchestrator.py`

```python
# Usage
from src.services.pipeline_orchestrator import PipelineOrchestrator
pipeline = PipelineOrchestrator(device="cuda")
result = pipeline.process_audio("audio.mp3")
```

---

### 4️⃣ **API Layer** (FastAPI)
- **Purpose**: HTTP endpoints for cloud deployment
- **Benefits**: Auto-docs, async, easy scaling
- **File**: `api/main.py`

```python
# Usage
# curl -X POST http://localhost:8000/process \
#   -F "file=@audio.mp3"
```

---

### 5️⃣ **Config Layer** (Settings Management)
- **Purpose**: Centralized configuration
- **Benefits**: Type-safe, environment-specific, no hardcoding
- **File**: `config/settings.py`

```python
# Usage
from src.config.settings import settings
print(settings.model.whisper_model)  # Type-safe access
```

---

### 6️⃣ **Utils Layer** (Cross-cutting)
- **Purpose**: Shared utilities
- **Files**: `logger.py`, `error_handlers.py`, `file_handlers.py`, `validators.py`

---

## 💎 Key Design Principles

| Principle | Implementation |
|-----------|-----------------|
| **Single Responsibility** | Each class has one reason to change |
| **Dependency Injection** | Config injected, not hardcoded |
| **Error Handling** | Custom exceptions, graceful degradation |
| **Logging** | Structured, contextual, searchable |
| **Type Safety** | Full type hints, Pydantic validation |
| **Testability** | Mock-friendly, isolated units |
| **Scalability** | Stateless, containerized, async |

---

## 📊 Data Flow

```
┌─────────────────────────────────────────────────────────────┐
│  External Interface (Notebook, API, Script)                 │
└─────────────────────┬───────────────────────────────────────┘
                      │
        ┌─────────────▼───────────────┐
        │ API Layer (FastAPI)         │
        │ - Routes: /process, etc     │
        │ - Validation (Pydantic)     │
        │ - Async handling            │
        └─────────────┬───────────────┘
                      │
        ┌─────────────▼───────────────┐
        │ Services Layer              │
        │ - PipelineOrchestrator      │
        │ - Error handling            │
        │ - Storage management        │
        └─────────────┬───────────────┘
                      │
        ┌─────────────▼───────────────┐
        │ Chains Layer (LangChain)    │
        │ - Prompt composition        │
        │ - Retry logic               │
        │ - Stream handling           │
        └─────────────┬───────────────┘
                      │
        ┌─────────────▼───────────────┐
        │ Models Layer                │
        │ - WhisperModel              │
        │ - BartModel                 │
        │ - LlamaModel                │
        └─────────────┬───────────────┘
                      │
        ┌─────────────▼───────────────┐
        │ External LLMs               │
        │ - Hugging Face              │
        │ - OpenAI (future)           │
        └─────────────────────────────┘

Utilities & Config (Available to all layers)
- logger.py: Structured logging
- error_handlers.py: Exception handling
- file_handlers.py: I/O operations
- validators.py: Input validation
- settings.py: Configuration
```

---

## 🔄 Request Flow (Example: Audio Processing)

```
1. Client sends POST /process with audio file
                    ↓
2. FastAPI validates request (Pydantic)
   - Check file type
   - Check file size
                    ↓
3. Call PipelineOrchestrator.process_audio()
                    ↓
4. Step 1: Transcribe
   - Load Whisper model (lazy loading)
   - Preprocess audio
   - Call model.inference()
   - Postprocess & validate
   - Log results
                    ↓
5. Step 2: Summarize
   - Load BART model
   - Preprocess text
   - Call model.inference()
   - Postprocess & validate
                    ↓
6. Step 3: Generate Insights
   - Load Llama model
   - Generate insights with prompt
   - Postprocess & validate
                    ↓
7. Save Results
   - Create output files (JSON, TXT)
   - Save to storage
   - Return paths to client
                    ↓
8. Return Response
   - All metadata
   - Output file paths
   - Timing information
                    ↓
9. Client downloads/processes results
```

---

## 🚀 Quick Start Commands

```bash
# Setup (first time)
make setup
cp .env.example .env
# Edit .env with your settings

# Development
make run-api                    # Start API server
make run-batch                  # Batch process
make notebook                   # Jupyter

# Testing
make test                       # Run all tests
make test-unit                  # Unit tests only
make lint                       # Code quality check

# Production
make docker-build               # Build container
make docker-up                  # Start container
docker logs -f ai-meeting-assistant  # View logs

# Cleanup
make clean                      # Remove artifacts
make clean-models               # Delete cached models
```

---

## 📈 Scalability Features

### ✅ Already Implemented
- [ ] Async API with FastAPI
- [ ] Batch processing script
- [ ] Model lazy loading
- [ ] Error handling & retries
- [ ] Structured logging
- [ ] Docker containerization
- [ ] Configuration management
- [ ] Dependency injection

### 🔜 Easy to Add
- [ ] Redis caching (models, embeddings)
- [ ] Database backend (PostgreSQL, MongoDB)
- [ ] Celery task queue
- [ ] Prometheus metrics
- [ ] JWT authentication
- [ ] Rate limiting
- [ ] Load balancing (NGINX)
- [ ] Kubernetes deployment

---

## 🛡️ Security Considerations

```
Input Validation
├── File type checking (audio only)
├── File size limits
├── Text length validation
└── Type hints (Pydantic)

Error Handling
├── Custom exceptions (no stack traces)
├── Graceful degradation
└── Sanitized error messages

Configuration
├── .env file (never commit)
├── Environment variables
└── Secrets management

Logging
├── No sensitive data in logs
├── Structured logging
└── Log rotation
```

---

## 📊 Performance Benchmarks (Approximate)

| Model | GPU (A100) | GPU (V100) | CPU |
|-------|-----------|-----------|-----|
| Whisper (base) | 1.5s | 2.5s | 30s |
| BART | 0.8s | 1.5s | 15s |
| Llama 7B | 1.5s | 3s | 45s |
| **End-to-End** | **4s** | **7s** | **90s** |

*Times for 5-minute audio recording*

---

## 🎓 Learning Path

### Week 1: Foundation
- [ ] Understand architecture
- [ ] Run local development setup
- [ ] Explore Jupyter notebook
- [ ] Review code structure

### Week 2: Models
- [ ] Study each model wrapper
- [ ] Write unit tests
- [ ] Experiment with parameters
- [ ] Profile performance

### Week 3: Integration
- [ ] Understand chains layer
- [ ] Study service layer
- [ ] Write integration tests
- [ ] Add new model (practice)

### Week 4: Production
- [ ] Review API layer
- [ ] Study deployment guide
- [ ] Set up Docker
- [ ] Deploy to cloud

---

## 🤝 Contributing

### Adding New Features

**Add a new model (e.g., GPT-4):**
```python
# 1. Create wrapper
class GPT4Model(BaseModel):
    def load_model(self): ...
    def preprocess(self, input): ...
    def inference(self, input, **kwargs): ...
    def postprocess(self, output): ...

# 2. Add to orchestrator
from src.models.gpt4_model import GPT4Model
self.gpt4 = GPT4Model(...)

# 3. Create chain
class GPT4Chain(BaseChain):
    def invoke(self, input): ...

# 4. Add service method
def generate_with_gpt4(self, text): ...

# 5. Add API endpoint
@app.post("/generate-gpt4")
async def generate_gpt4(request: Request): ...

# 6. Write tests
def test_gpt4_model(): ...
```

### Code Standards
- [ ] Type hints on all functions
- [ ] Docstrings for classes/functions
- [ ] Unit tests for new code
- [ ] Error handling with custom exceptions
- [ ] Logging for debugging
- [ ] No hardcoded values

---

## 📚 File Reference

| Task | Primary File |
|------|--------------|
| Add model | `src/models/base_model.py` ➜ `src/models/new_model.py` |
| Add service | `src/services/pipeline_orchestrator.py` |
| Add API endpoint | `src/api/main.py` |
| Configure setting | `src/config/settings.py` |
| Add test | `tests/unit/test_*.py` |
| Document | `docs/*.md` |
| Deploy | `docker/docker-compose.yml` |

---

## ❓ FAQ

**Q: How do I use this locally?**
```bash
python -c "from src.services.pipeline_orchestrator import PipelineOrchestrator; p = PipelineOrchestrator(); print(p.process_audio('audio.mp3'))"
```

**Q: How do I deploy to cloud?**
```bash
docker build -t app . && docker push registry.com/app
kubectl apply -f deployment.yaml
```

**Q: How do I add monitoring?**
See `docs/DEPLOYMENT.md` → Monitoring section

**Q: How do I improve performance?**
See `docs/DEPLOYMENT.md` → Performance Optimization section

---

## 📞 Support

- **Documentation**: `docs/`
- **Architecture**: `ARCHITECTURE.md`
- **Deployment**: `docs/DEPLOYMENT.md`
- **API**: `docs/API.md`
- **Development**: `docs/DEVELOPMENT.md`

---

## 🎯 Next Steps

1. ✅ Review this architecture
2. ⬜ Set up local environment (`make setup`)
3. ⬜ Run Jupyter notebook
4. ⬜ Test API server (`make run-api`)
5. ⬜ Deploy to Docker (`make docker-up`)
6. ⬜ Add your first custom feature

**Happy building! 🚀**
