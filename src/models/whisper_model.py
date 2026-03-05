"""Whisper speech-to-text model wrapper."""

from typing import Any
import whisper
from .base_model import BaseModel


class WhisperModel(BaseModel):
    """Whisper speech-to-text model wrapper."""
    
    def __init__(self, model_name: str = "base", device: str = "cuda"):
        """
        Initialize Whisper model.
        
        Args:
            model_name: Model size (tiny, base, small, medium, large)
            device: Device to run on (cuda, cpu)
        """
        super().__init__(model_name, device)
        self.model_name = model_name
    
    def load_model(self) -> None:
        """Load Whisper model."""
        print(f"Loading Whisper model: {self.model_name}")
        self.model = whisper.load_model(self.model_name, device=self.device)
        self.eval()
    
    def preprocess(self, input_data: Any) -> str:
        """
        Preprocess audio file path.
        
        Args:
            input_data: Path to audio file (str or Path)
        
        Returns:
            Path to audio file
        """
        # Could add validation here
        return str(input_data)
    
    def inference(self, audio_path: str, language: str = None, **kwargs) -> dict:
        """
        Run Whisper transcription.
        
        Args:
            audio_path: Path to audio file
            language: Language code (optional)
            **kwargs: Additional whisper options
        
        Returns:
            Whisper output dictionary
        """
        options = {
            "language": language,
            **kwargs
        }
        # Remove None values
        options = {k: v for k, v in options.items() if v is not None}
        
        result = self.model.transcribe(audio_path, **options)
        return result
    
    def postprocess(self, raw_output: dict) -> str:
        """
        Extract text from Whisper output.
        
        Args:
            raw_output: Whisper output dictionary
        
        Returns:
            Transcribed text
        """
        return raw_output.get("text", "").strip()
    
    def forward(self, audio_path: str, language: str = None, **kwargs) -> str:
        """Full pipeline with language detection."""
        if not self._is_loaded:
            self.load_model()
            self._is_loaded = True
        
        audio_path = self.preprocess(audio_path)
        raw_output = self.inference(audio_path, language=language, **kwargs)
        return self.postprocess(raw_output)


if __name__ == "__main__":
    # Example usage
    model = WhisperModel(model_name="base", device="cpu")
    # transcription = model("path/to/audio.mp3")
    # print(transcription)
