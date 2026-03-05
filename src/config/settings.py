"""Configuration management using Pydantic Settings."""

from pydantic_settings import BaseSettings
from typing import Optional
from pathlib import Path


class ModelConfig(BaseSettings):
    """Model-specific configurations."""
    
    whisper_model: str = "base"  # tiny, base, small, medium, large
    whisper_device: str = "cuda"  # cuda, cpu
    
    bart_model: str = "facebook/bart-large-cnn"
    bart_device: str = "cuda"
    
    llama_model: str = "meta-llama/Llama-2-7b-chat-hf"
    llama_device: str = "cuda"
    
    class Config:
        env_file = ".env"
        env_prefix = "MODEL_"


class ProcessingConfig(BaseSettings):
    """Processing pipeline configurations."""
    
    # Audio processing
    chunk_size: int = 30 * 1000  # 30 seconds
    overlap: int = 2000  # 2 seconds overlap
    
    # Summarization
    summary_max_length: int = 150
    summary_min_length: int = 50
    
    # Insights
    insight_temperature: float = 0.7
    insight_max_tokens: int = 500
    
    # Retry logic
    max_retries: int = 3
    retry_wait_seconds: int = 2
    
    class Config:
        env_file = ".env"
        env_prefix = "PROCESSING_"


class StorageConfig(BaseSettings):
    """Storage configurations."""
    
    input_dir: Path = Path("data/input")
    output_dir: Path = Path("data/output")
    cache_dir: Path = Path(".cache/models")
    
    # Optional: Database config
    db_url: Optional[str] = None
    
    class Config:
        env_file = ".env"
        env_prefix = "STORAGE_"


class APIConfig(BaseSettings):
    """API server configurations."""
    
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = False
    reload: bool = False
    workers: int = 4
    
    class Config:
        env_file = ".env"
        env_prefix = "API_"


class LoggingConfig(BaseSettings):
    """Logging configurations."""
    
    level: str = "INFO"
    format: str = "json"  # json, text
    log_file: Optional[Path] = Path("logs/app.log")
    
    class Config:
        env_file = ".env"
        env_prefix = "LOG_"


class Settings(BaseSettings):
    """Main settings class combining all configs."""
    
    # Environment
    environment: str = "development"  # development, staging, production
    
    # Component configs
    model: ModelConfig = ModelConfig()
    processing: ProcessingConfig = ProcessingConfig()
    storage: StorageConfig = StorageConfig()
    api: APIConfig = APIConfig()
    logging: LoggingConfig = LoggingConfig()
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()

if __name__ == "__main__":
    print(settings.model_dump_json(indent=2))
