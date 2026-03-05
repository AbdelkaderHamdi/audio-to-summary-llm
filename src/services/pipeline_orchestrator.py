"""Main pipeline orchestrator service."""

from typing import Dict, Any, Optional
from pathlib import Path
import logging
from datetime import datetime

from src.models.whisper_model import WhisperModel
from src.models.bart_model import BartModel
from src.models.llama_model import LlamaModel
from src.config.settings import settings
from src.utils.logger import get_logger
from src.utils.file_handlers import save_output
from src.utils.error_handlers import handle_errors


logger = get_logger(__name__)


class PipelineOrchestrator:
    """Orchestrates the complete AI pipeline: transcription → summary → insights."""
    
    def __init__(
        self,
        whisper_model_name: Optional[str] = None,
        bart_model_name: Optional[str] = None,
        llama_model_name: Optional[str] = None,
        device: str = "cuda"
    ):
        """
        Initialize pipeline with models.
        
        Args:
            whisper_model_name: Whisper model size
            bart_model_name: BART model identifier
            llama_model_name: Llama model identifier
            device: Device to run on
        """
        self.device = device
        
        # Initialize models lazily
        self.whisper = WhisperModel(
            model_name=whisper_model_name or settings.model.whisper_model,
            device=device
        )
        self.bart = BartModel(
            model_name=bart_model_name or settings.model.bart_model,
            device=device
        )
        self.llama = LlamaModel(
            model_name=llama_model_name or settings.model.llama_model,
            device=device
        )
        
        logger.info("Pipeline initialized")
    
    @handle_errors(default_return={})
    def transcribe(self, audio_path: str, **kwargs) -> Dict[str, Any]:
        """
        Step 1: Transcribe audio to text.
        
        Args:
            audio_path: Path to audio file
            **kwargs: Additional Whisper options
        
        Returns:
            Dictionary with transcription details
        """
        logger.info(f"Starting transcription: {audio_path}")
        
        try:
            transcription = self.whisper(audio_path, **kwargs)
            result = {
                "audio_path": str(audio_path),
                "transcription": transcription,
                "word_count": len(transcription.split()),
                "timestamp": datetime.now().isoformat()
            }
            
            logger.info(f"Transcription complete: {result['word_count']} words")
            return result
        
        except Exception as e:
            logger.error(f"Transcription failed: {str(e)}")
            raise
    
    @handle_errors(default_return={})
    def summarize(self, text: str, **kwargs) -> Dict[str, Any]:
        """
        Step 2: Summarize transcription.
        
        Args:
            text: Text to summarize
            **kwargs: Additional BART options
        
        Returns:
            Dictionary with summary details
        """
        logger.info(f"Starting summarization: {len(text)} characters")
        
        try:
            summary = self.bart(text, **kwargs)
            result = {
                "original_length": len(text),
                "original_word_count": len(text.split()),
                "summary": summary,
                "summary_length": len(summary),
                "summary_word_count": len(summary.split()),
                "compression_ratio": len(text) / len(summary),
                "timestamp": datetime.now().isoformat()
            }
            
            logger.info(
                f"Summarization complete: "
                f"{result['original_word_count']} → "
                f"{result['summary_word_count']} words"
            )
            return result
        
        except Exception as e:
            logger.error(f"Summarization failed: {str(e)}")
            raise
    
    @handle_errors(default_return={})
    def generate_insights(self, summary: str, **kwargs) -> Dict[str, Any]:
        """
        Step 3: Generate insights from summary.
        
        Args:
            summary: Summary text
            **kwargs: Additional Llama options
        
        Returns:
            Dictionary with insights
        """
        logger.info(f"Starting insight generation from summary")
        
        try:
            insights = self.llama.extract_insights(summary, **kwargs)
            result = {
                "insights": insights,
                "timestamp": datetime.now().isoformat()
            }
            
            logger.info(f"Insights generated successfully")
            return result
        
        except Exception as e:
            logger.error(f"Insight generation failed: {str(e)}")
            raise
    
    @handle_errors(default_return=None)
    def process_audio(
        self,
        audio_path: str,
        output_dir: Optional[str] = None,
        save_results: bool = True,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Full pipeline: transcribe → summarize → generate insights.
        
        Args:
            audio_path: Path to audio file
            output_dir: Directory to save results (optional)
            save_results: Whether to save results to disk
            **kwargs: Additional model options
        
        Returns:
            Complete pipeline results
        """
        logger.info(f"Starting full pipeline for: {audio_path}")
        start_time = datetime.now()
        
        try:
            # Step 1: Transcribe
            transcription_result = self.transcribe(audio_path, **kwargs)
            transcription_text = transcription_result["transcription"]
            
            # Step 2: Summarize
            summary_result = self.summarize(transcription_text, **kwargs)
            summary_text = summary_result["summary"]
            
            # Step 3: Generate insights
            insights_result = self.generate_insights(summary_text, **kwargs)
            
            # Combine all results
            pipeline_result = {
                "audio_file": str(audio_path),
                "transcription": transcription_result,
                "summary": summary_result,
                "insights": insights_result,
                "total_duration_seconds": (
                    datetime.now() - start_time
                ).total_seconds()
            }
            
            # Save results if requested
            if save_results:
                output_path = output_dir or settings.storage.output_dir
                saved_files = save_output(pipeline_result, output_path)
                pipeline_result["saved_files"] = saved_files
            
            logger.info(
                f"Pipeline complete in {pipeline_result['total_duration_seconds']:.2f}s"
            )
            return pipeline_result
        
        except Exception as e:
            logger.error(f"Pipeline failed: {str(e)}")
            raise
    
    def cleanup(self) -> None:
        """Release model resources."""
        logger.info("Cleaning up models...")
        self.whisper.clean_up()
        self.bart.clean_up()
        self.llama.clean_up()
    
    def get_status(self) -> Dict[str, Any]:
        """Get pipeline status and model info."""
        return {
            "whisper": self.whisper.get_model_info(),
            "bart": self.bart.get_model_info(),
            "llama": self.llama.get_model_info(),
            "device": self.device,
            "timestamp": datetime.now().isoformat()
        }


if __name__ == "__main__":
    # Example usage
    orchestrator = PipelineOrchestrator(device="cpu")
    # result = orchestrator.process_audio("path/to/audio.mp3")
    # print(result)
    # orchestrator.cleanup()
