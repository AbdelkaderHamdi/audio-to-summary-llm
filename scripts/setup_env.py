"""Environment setup script."""

import os
import sys
from pathlib import Path


def create_directories():
    """Create necessary directories."""
    directories = [
        "data/input",
        "data/output",
        ".cache/models",
        "logs"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✓ Created directory: {directory}")


def create_env_file():
    """Create .env file from template."""
    env_template = """
# Environment Configuration

# Model Settings
MODEL_WHISPER_MODEL=base
MODEL_WHISPER_DEVICE=cuda
MODEL_BART_MODEL=facebook/bart-large-cnn
MODEL_BART_DEVICE=cuda
MODEL_LLAMA_MODEL=meta-llama/Llama-2-7b-chat-hf
MODEL_LLAMA_DEVICE=cuda

# Processing Settings
PROCESSING_CHUNK_SIZE=30000
PROCESSING_SUMMARY_MAX_LENGTH=150
PROCESSING_SUMMARY_MIN_LENGTH=50
PROCESSING_MAX_RETRIES=3

# Storage Settings
STORAGE_INPUT_DIR=data/input
STORAGE_OUTPUT_DIR=data/output
STORAGE_CACHE_DIR=.cache/models

# API Settings
API_HOST=0.0.0.0
API_PORT=8000
API_DEBUG=false

# Logging Settings
LOG_LEVEL=INFO
LOG_FORMAT=json
LOG_FILE=logs/app.log
"""
    
    env_file = Path(".env")
    if not env_file.exists():
        env_file.write_text(env_template.strip())
        print("✓ Created .env file")
    else:
        print("ℹ .env file already exists")


def install_dependencies():
    """Install Python dependencies."""
    print("\nInstalling dependencies...")
    os.system(f"{sys.executable} -m pip install -r requirements.txt")
    print("✓ Dependencies installed")


def download_models():
    """Download pre-trained models."""
    print("\nDownloading models (this may take a while)...")
    
    try:
        import torch
        from transformers import AutoTokenizer, AutoModelForCausalLM
        import whisper
        
        print("Downloading Whisper...")
        whisper.load_model("base")
        print("✓ Whisper downloaded")
        
        print("Downloading BART...")
        from transformers import BartTokenizer, BartForConditionalGeneration
        BartTokenizer.from_pretrained("facebook/bart-large-cnn")
        BartForConditionalGeneration.from_pretrained("facebook/bart-large-cnn")
        print("✓ BART downloaded")
        
        print("Downloading Llama (requires HuggingFace token)...")
        # This will prompt for HuggingFace token
        # AutoTokenizer.from_pretrained("meta-llama/Llama-2-7b-chat-hf")
        # AutoModelForCausalLM.from_pretrained("meta-llama/Llama-2-7b-chat-hf")
        print("⚠ Skipping Llama - requires HuggingFace token")
    
    except Exception as e:
        print(f"⚠ Model download skipped: {e}")


def main():
    """Run setup."""
    print("=" * 50)
    print("AI Meeting Assistant - Setup")
    print("=" * 50)
    
    print("\nCreating directories...")
    create_directories()
    
    print("\nSetting up environment file...")
    create_env_file()
    
    print("\nInstalling dependencies...")
    try:
        install_dependencies()
    except Exception as e:
        print(f"✗ Dependencies installation failed: {e}")
        return False
    
    print("\n" + "=" * 50)
    print("Setup completed!")
    print("=" * 50)
    print("\nNext steps:")
    print("1. Update .env file with your settings")
    print("2. (Optional) Run: python scripts/download_models.py")
    print("3. Run: python -m src.api.main (for API server)")
    print("   Or: python scripts/batch_process.py (for batch processing)")
    print("   Or: jupyter notebook Smart_Meeting_Assistant.ipynb")
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
