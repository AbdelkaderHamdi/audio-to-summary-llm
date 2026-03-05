"""Llama 3.2 text generation model wrapper."""

from typing import Any
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch
from .base_model import BaseModel


class LlamaModel(BaseModel):
    """Llama 3.2 text generation model wrapper."""
    
    def __init__(
        self,
        model_name: str = "meta-llama/Llama-2-7b-chat-hf",
        device: str = "cuda"
    ):
        """
        Initialize Llama model.
        
        Args:
            model_name: HuggingFace model identifier
            device: Device to run on (cuda, cpu)
        """
        super().__init__(model_name, device)
    
    def load_model(self) -> None:
        """Load Llama model and tokenizer."""
        print(f"Loading Llama model: {self.model_name}")
        
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        
        # Load with quantization for memory efficiency
        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_name,
            torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
            device_map="auto" if self.device == "cuda" else None
        )
        
        if self.device == "cpu":
            self.model = self.model.to(self.device)
        
        self.eval()
    
    def preprocess(self, input_data: Any) -> dict:
        """
        Prepare prompt input.
        
        Args:
            input_data: Text prompt or context
        
        Returns:
            Tokenized prompt
        """
        # Add chat template if available
        if hasattr(self.tokenizer, 'apply_chat_template'):
            messages = [{"role": "user", "content": input_data}]
            prompt = self.tokenizer.apply_chat_template(
                messages,
                tokenize=False,
                add_generation_prompt=True
            )
        else:
            prompt = f"{input_data}"
        
        tokens = self.tokenizer(
            prompt,
            return_tensors="pt",
            truncation=True,
            max_length=2048
        )
        
        return {k: v.to(self.device) for k, v in tokens.items()}
    
    def inference(self, processed_input: dict, **kwargs) -> dict:
        """
        Generate text using Llama.
        
        Args:
            processed_input: Tokenized prompt
            **kwargs: Generation options
        
        Returns:
            Generated token IDs
        """
        # Default parameters
        params = {
            "max_new_tokens": kwargs.get("max_new_tokens", 500),
            "temperature": kwargs.get("temperature", 0.7),
            "top_p": kwargs.get("top_p", 0.95),
            "do_sample": True,
        }
        
        with torch.no_grad():
            output_ids = self.model.generate(
                processed_input["input_ids"],
                **params
            )
        
        return {"output_ids": output_ids}
    
    def postprocess(self, raw_output: dict) -> str:
        """
        Decode generated tokens to text.
        
        Args:
            raw_output: Generated token IDs
        
        Returns:
            Generated text
        """
        generated_text = self.tokenizer.decode(
            raw_output["output_ids"][0],
            skip_special_tokens=True
        )
        return generated_text.strip()
    
    def extract_insights(self, summary: str, **kwargs) -> str:
        """
        Generate insights from a summary.
        
        Args:
            summary: Summary text
            **kwargs: Generation options
        
        Returns:
            Generated insights
        """
        prompt = f"""Based on this summary, provide 3-5 key insights and recommendations:

Summary: {summary}

Insights:"""
        
        return self(prompt, **kwargs)


if __name__ == "__main__":
    # Example usage
    # model = LlamaModel(device="cpu")
    # insights = model.extract_insights("Your summary here...")
    # print(insights)
