"""BART summarization model wrapper."""

from typing import Any
from transformers import BartForConditionalGeneration, BartTokenizer
from .base_model import BaseModel


class BartModel(BaseModel):
    """BART summarization model wrapper."""
    
    def __init__(
        self,
        model_name: str = "facebook/bart-large-cnn",
        device: str = "cuda"
    ):
        """
        Initialize BART model.
        
        Args:
            model_name: HuggingFace model identifier
            device: Device to run on (cuda, cpu)
        """
        super().__init__(model_name, device)
    
    def load_model(self) -> None:
        """Load BART model and tokenizer."""
        print(f"Loading BART model: {self.model_name}")
        self.tokenizer = BartTokenizer.from_pretrained(self.model_name)
        self.model = BartForConditionalGeneration.from_pretrained(
            self.model_name
        ).to(self.device)
        self.eval()
    
    def preprocess(self, input_data: Any) -> dict:
        """
        Tokenize input text.
        
        Args:
            input_data: Text to summarize
        
        Returns:
            Tokenized input
        """
        if isinstance(input_data, str):
            # Truncate if too long
            max_length = 1024
            if len(input_data) > max_length * 4:
                input_data = input_data[:max_length * 4]
        
        tokens = self.tokenizer(
            input_data,
            max_length=1024,
            truncation=True,
            return_tensors="pt"
        )
        return {k: v.to(self.device) for k, v in tokens.items()}
    
    def inference(self, processed_input: dict, **kwargs) -> dict:
        """
        Generate summary.
        
        Args:
            processed_input: Tokenized input
            **kwargs: Options (max_length, min_length, num_beams, etc.)
        
        Returns:
            Generated token IDs
        """
        # Default parameters
        params = {
            "max_length": kwargs.get("max_length", 150),
            "min_length": kwargs.get("min_length", 50),
            "num_beams": kwargs.get("num_beams", 4),
            "early_stopping": True,
        }
        
        with torch.no_grad():
            summary_ids = self.model.generate(
                processed_input["input_ids"],
                **params
            )
        
        return {"summary_ids": summary_ids}
    
    def postprocess(self, raw_output: dict) -> str:
        """
        Decode summary tokens to text.
        
        Args:
            raw_output: Generated token IDs
        
        Returns:
            Decoded summary text
        """
        summary_text = self.tokenizer.batch_decode(
            raw_output["summary_ids"],
            skip_special_tokens=True
        )[0]
        return summary_text.strip()


if __name__ == "__main__":
    import torch
    # Example usage
    # model = BartModel(device="cpu")
    # summary = model("Long text here...")
    # print(summary)
