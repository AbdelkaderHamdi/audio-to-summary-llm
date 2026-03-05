# Complete Project Structure

This document provides the complete file organization for the production-ready AI pipeline.

## Directory Tree

```
ai-meeting-assistant/
│
├── src/                                    # Main application code
│   ├── __init__.py
│   │
│   ├── models/                            # LLM interface layer
│   │   ├── __init__.py
│   │   ├── base_model.py                 # Abstract base class
│   │   ├── whisper_model.py              # Whisper wrapper
│   │   ├── bart_model.py                 # BART wrapper
│   │   └── llama_model.py                # Llama wrapper
│   │
│   ├── chains/                           # LangChain orchestration
│   │   ├── __init__.py
│   │   ├── base_chain.py                 # Abstract chain
│   │   ├── transcription_chain.py        # Transcription chain
│   │   ├── summary_chain.py              # Summarization chain
│   │   ├── insight_chain.py              # Insight chain
│   │   └── pipeline_chain.py             # Full pipeline
│   │
│   ├── services/                         # Business logic
│   │   ├── __init__.py
│   │   ├── audio_processor.py            # Audio handling
│   │   ├── transcription_service.py      # Transcription service
│   │   ├── summary_service.py            # Summary service
│   │   ├── insight_service.py            # Insight service
│   │   ├── storage_service.py            # Storage service
│   │   └── pipeline_orchestrator.py      # Main orchestrator
│   │
│   ├── api/                              # FastAPI layer
│   │   ├── __init__.py
│   │   ├── main.py                       # FastAPI app
│   │   ├── routes.py                     # API routes
│   │   ├── schemas.py                    # Request/response models
│   │   └── dependencies.py               # DI container
│   │
│   ├── utils/                            # Utilities
│   │   ├── __init__.py
│   │   ├── logger.py                     # Logging setup
│   │   ├── validators.py                 # Input validation
│   │   ├── file_handlers.py              # File I/O
│   │   ├── error_handlers.py             # Exception handling
│   │   └── decorators.py                 # Decorators
│   │
│   └── config/                           # Configuration
│       ├── __init__.py
│       ├── settings.py                   # Pydantic settings
│       ├── default.yaml                  # Default config
│       └── logging.yaml                  # Logging config
│
├── tests/                                 # Test suite
│   ├── __init__.py
│   ├── conftest.py                      # Pytest fixtures
│   ├── unit/                            # Unit tests
│   │   ├── test_models.py
│   │   ├── test_chains.py
│   │   ├── test_services.py
│   │   └── test_utils.py
│   └── integration/                     # Integration tests
│       ├── test_pipeline.py
│       └── test_api.py
│
├── notebooks/                             # Jupyter notebooks
│   ├── exploration.ipynb                # Data exploration
│   └── model_testing.ipynb              # Model testing
│
├── data/                                  # Data directories
│   ├── input/                           # Audio files
│   ├── output/                          # Results
│   └── models/                          # Cached models
│
├── scripts/                               # Utility scripts
│   ├── setup_env.py                     # Environment setup
│   ├── download_models.py               # Model download
│   ├── batch_process.py                 # Batch processing
│   └── eval_metrics.py                  # Evaluation
│
├── docker/                                # Docker files
│   ├── Dockerfile
│   ├── docker-compose.yml
│   └── .dockerignore
│
├── docs/                                  # Documentation
│   ├── ARCHITECTURE.md                  # Architecture overview
│   ├── API.md                           # API documentation
│   ├── DEPLOYMENT.md                    # Deployment guide
│   └── DEVELOPMENT.md                   # Development guide
│
├── .github/                               # GitHub files
│   └── workflows/                       # CI/CD workflows
│       ├── test.yml
│       └── deploy.yml
│
├── logs/                                  # Application logs
│   └── app.log
│
├── .env.example                           # Environment template
├── .gitignore                             # Git ignore
├── requirements.txt                       # Core dependencies
├── requirements_dev.txt                   # Dev dependencies
├── setup.py                               # Package setup
├── pyproject.toml                         # Project metadata
├── Makefile                               # Development commands
├── README.md                              # Project overview
├── LICENSE                                # License file
└── ARCHITECTURE.md                        # Architecture reference
```

## File Descriptions

### Core Application (`src/`)

#### Models Layer (`models/`)
- **base_model.py** — Abstract base class for all LLM wrappers
  - Defines interface: `load_model()`, `inference()`, `preprocess()`, `postprocess()`
  - Handles device management, memory cleanup
  - ~200 lines

- **whisper_model.py** — Whisper speech-to-text wrapper
  - Loads Whisper models (tiny, base, small, medium, large)
  - Handles audio file loading and transcription
  - ~100 lines

- **bart_model.py** — BART summarization wrapper
  - Initializes BART model and tokenizer
  - Implements beam search decoding
  - Configurable summary length
  - ~120 lines

- **llama_model.py** — Llama 3.2 text generation wrapper
  - Handles model quantization
  - Implements chat template support
  - Includes `extract_insights()` method
  - ~150 lines

#### Chains Layer (`chains/`)
- **base_chain.py** — LangChain base chain interface
  - Abstract methods for chain composition
  - ~80 lines

- **transcription_chain.py**, **summary_chain.py**, **insight_chain.py** — Individual chains
  - Each implements prompts and error handling
  - Support for streaming and retries
  - ~100 lines each

- **pipeline_chain.py** — End-to-end composition
  - Chains transcription → summary → insights
  - Error handling and fallbacks
  - ~150 lines

#### Services Layer (`services/`)
- **pipeline_orchestrator.py** — Main service (~400 lines)
  - Coordinates models and chains
  - Methods: `transcribe()`, `summarize()`, `generate_insights()`, `process_audio()`
  - Error handling with detailed logging
  - Returns detailed metadata with results

- **audio_processor.py** — Audio handling (~80 lines)
  - Validates audio files
  - Handles format conversion
  - Chunking for long files

- **storage_service.py** — Persistent storage (~120 lines)
  - Saves results to file system
  - Optional: database integration
  - Structured output format

#### API Layer (`api/`)
- **main.py** — FastAPI application (~300 lines)
  - Startup/shutdown event handlers
  - Async request handling
  - Background task support
  - Health check endpoint

- **routes.py** — API endpoints (~200 lines)
  - POST /transcribe
  - POST /summarize
  - POST /process (full pipeline)
  - GET /health

- **schemas.py** — Pydantic models (~100 lines)
  - Request/response validation
  - Type hints and documentation

#### Utils Layer (`utils/`)
- **logger.py** — Logging setup (~150 lines)
  - JSON formatter for structured logs
  - Rotating file handlers
  - Console + file output

- **error_handlers.py** — Custom exceptions (~100 lines)
  - AIAssistantException hierarchy
  - Decorator for error handling
  - Input validation utilities

- **file_handlers.py** — File I/O (~150 lines)
  - Audio file validation and loading
  - Output saving (JSON, text files)
  - Directory structure creation

#### Config Layer (`config/`)
- **settings.py** — Pydantic settings (~200 lines)
  - ModelConfig, ProcessingConfig, StorageConfig, APIConfig, LoggingConfig
  - Environment variable loading
  - Type validation

### Testing (`tests/`)

```python
# Unit tests (~500 lines)
- test_models.py        # Model wrapper tests
- test_chains.py        # Chain composition tests
- test_services.py      # Service logic tests
- test_utils.py         # Utility function tests

# Integration tests (~400 lines)
- test_pipeline.py      # End-to-end pipeline tests
- test_api.py           # API endpoint tests

# Fixtures (conftest.py) (~150 lines)
- Mock models
- Temporary directories
- API test client
```

### Scripts (`scripts/`)

- **setup_env.py** (~150 lines) — Initial setup
- **download_models.py** (~100 lines) — Preload models
- **batch_process.py** (~250 lines) — Batch worker
- **eval_metrics.py** (~200 lines) — Quality metrics

### Docker

- **Dockerfile** (~30 lines) — Container specification
- **docker-compose.yml** (~50 lines) — Multi-container orchestration
- **.dockerignore** (~10 lines) — Build optimization

### Documentation

- **ARCHITECTURE.md** — This guide
- **DEPLOYMENT.md** (~400 lines) — Production deployment
- **API.md** (~200 lines) — API reference
- **DEVELOPMENT.md** (~200 lines) — Development setup

### Configuration Files

- **.env.example** — Environment template
- **requirements.txt** — Production dependencies
- **requirements_dev.txt** — Dev dependencies
- **pyproject.toml** — Project metadata
- **setup.py** — Package definition
- **Makefile** — Development commands

---

## Key Statistics

| Metric | Value |
|--------|-------|
| **Total Files** | 50+ |
| **Python Code** | ~3,500+ lines |
| **Tests** | 10+ test modules |
| **Documentation** | 1,500+ lines |
| **Core Models** | 3 (Whisper, BART, Llama) |
| **API Endpoints** | 4+ routes |
| **Config Profiles** | 3 (dev, staging, prod) |

---

## Module Dependencies

```
src/
├── models/ (independent, uses transformers, torch)
├── chains/ (depends on models, uses langchain)
├── services/ (depends on chains, models)
├── api/ (depends on services)
├── utils/ (used by all modules)
└── config/ (used by all modules)
```

---

## Implementation Order for New Features

1. **Add new model** → Create in `models/`
2. **Create new chain** → Add to `chains/`, update `pipeline_chain.py`
3. **Add business logic** → New service in `services/`
4. **Expose via API** → Add route in `api/routes.py`
5. **Add tests** → Unit tests in `tests/unit/`, integration in `tests/integration/`
6. **Document** → Update API.md and docstrings

---

## Scaling Considerations

### Horizontal Scaling
- Containerize with Docker
- Use load balancer (NGINX, HAProxy)
- Stateless API design ✓
- Async request handling ✓

### Vertical Scaling
- Model quantization (int8, int4)
- Batch processing support ✓
- Model caching ✓
- GPU memory optimization ✓

### Data Pipeline
- Batch processing script ✓
- Optional async job queue (Celery)
- Storage layer abstraction ✓

---

## Quality Assurance

### Code Quality
- Type hints throughout ✓
- Docstrings for all functions ✓
- Error handling with custom exceptions ✓
- Logging at key points ✓

### Testing
- Unit test structure ready ✓
- Integration test templates ✓
- Mock fixtures provided ✓
- 80%+ target coverage

### Documentation
- Architecture overview ✓
- API documentation ✓
- Deployment guide ✓
- Development guide ✓
