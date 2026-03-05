"""Base model class for LLM wrappers."""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
import torch


class BaseModel(ABC):
    """Abstract base class for LLM wrappers."""
    
    def __init__(self, model_name: str, device: str = "cuda"):
        """
        Initialize base model.
        
        Args:
            model_name: Model identifier (HuggingFace, local path, etc.)
            device: Device to run model on (cuda, cpu, mps)
        """
        self.model_name = model_name
        self.device = self._validate_device(device)
        self.model = None
        self.tokenizer = None
        self._is_loaded = False
    
    @staticmethod
    def _validate_device(device: str) -> str:
        """Validate and select appropriate device."""
        if device == "cuda" and not torch.cuda.is_available():
            print("CUDA not available, falling back to CPU")
            return "cpu"
        return device
    
    @abstractmethod
    def load_model(self) -> None:
        """Load model and tokenizer. Implement in subclass."""
        pass
    
    @abstractmethod
    def preprocess(self, input_data: Any) -> Any:
        """Preprocess input data. Implement in subclass."""
        pass
    
    @abstractmethod
    def inference(self, processed_input: Any, **kwargs) -> Any:
        """Run inference. Implement in subclass."""
        pass
    
    @abstractmethod
    def postprocess(self, raw_output: Any) -> str:
        """Postprocess model output. Implement in subclass."""
        pass
    
    def forward(self, input_data: Any, **kwargs) -> str:
        """Full pipeline: preprocess → inference → postprocess."""
        if not self._is_loaded:
            self.load_model()
            self._is_loaded = True
        
        processed = self.preprocess(input_data)
        raw_output = self.inference(processed, **kwargs)
        return self.postprocess(raw_output)
    
    def __call__(self, input_data: Any, **kwargs) -> str:
        """Make model callable."""
        return self.forward(input_data, **kwargs)
    
    def to(self, device: str) -> "BaseModel":
        """Move model to device."""
        self.device = self._validate_device(device)
        if self.model is not None:
            self.model = self.model.to(self.device)
        return self
    
    def eval(self) -> "BaseModel":
        """Set model to evaluation mode."""
        if self.model is not None:
            self.model.eval()
        return self
    
    def clean_up(self) -> None:
        """Release model resources."""
        if self.model is not None:
            del self.model
            self.model = None
        if self.tokenizer is not None:
            del self.tokenizer
            self.tokenizer = None
        self._is_loaded = False
        torch.cuda.empty_cache() if self.device == "cuda" else None
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get model metadata."""
        return {
            "model_name": self.model_name,
            "device": self.device,
            "is_loaded": self._is_loaded
        }
