"""FastAPI application and endpoints."""

from fastapi import FastAPI, File, UploadFile, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import Optional
import tempfile
from pathlib import Path

from src.services.pipeline_orchestrator import PipelineOrchestrator
from src.config.settings import settings
from src.utils.logger import get_logger

logger = get_logger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="AI Meeting Assistant API",
    description="Convert audio to transcriptions, summaries, and insights",
    version="1.0.0"
)

# Global pipeline instance (reuse across requests)
pipeline = None


@app.on_event("startup")
async def startup_event():
    """Initialize pipeline on startup."""
    global pipeline
    logger.info("Starting up API server...")
    pipeline = PipelineOrchestrator(device="cuda")
    logger.info("Pipeline initialized")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    global pipeline
    logger.info("Shutting down API server...")
    if pipeline:
        pipeline.cleanup()


# Request/Response models
class TranscriptionRequest(BaseModel):
    """Transcription request."""
    language: Optional[str] = Field(None, description="Language code (optional)")


class SummaryRequest(BaseModel):
    """Summarization request."""
    max_length: Optional[int] = Field(
        150,
        description="Maximum summary length"
    )
    min_length: Optional[int] = Field(
        50,
        description="Minimum summary length"
    )


class PipelineRequest(BaseModel):
    """Full pipeline request."""
    save_results: bool = Field(
        True,
        description="Whether to save results to file"
    )


class PipelineResponse(BaseModel):
    """Pipeline response."""
    status: str
    audio_file: str
    transcription_words: int
    summary_compression: float
    total_duration_seconds: float
    results_saved: bool


# API Endpoints
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    if pipeline:
        return {
            "status": "healthy",
            "pipeline_status": pipeline.get_status()
        }
    return {
        "status": "initializing",
        "message": "Pipeline is still initializing"
    }


@app.post("/transcribe")
async def transcribe_audio(
    file: UploadFile = File(...),
    request: TranscriptionRequest = None
):
    """
    Transcribe audio file.
    
    - **file**: Audio file to transcribe
    - **language**: Optional language code
    
    Returns transcription text
    """
    if not pipeline:
        raise HTTPException(
            status_code=503,
            detail="Pipeline not initialized"
        )
    
    try:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
            content = await file.read()
            tmp.write(content)
            tmp_path = tmp.name
        
        try:
            # Transcribe
            kwargs = {}
            if request and request.language:
                kwargs["language"] = request.language
            
            result = pipeline.transcribe(tmp_path, **kwargs)
            
            return {
                "status": "success",
                "transcription": result["transcription"],
                "word_count": result["word_count"]
            }
        
        finally:
            # Cleanup temp file
            Path(tmp_path).unlink()
    
    except Exception as e:
        logger.error(f"Transcription API error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Transcription failed: {str(e)}"
        )


@app.post("/summarize")
async def summarize_text(
    text: str,
    request: SummaryRequest = None
):
    """
    Summarize text.
    
    - **text**: Text to summarize
    - **max_length**: Maximum summary length
    - **min_length**: Minimum summary length
    
    Returns summary
    """
    if not pipeline:
        raise HTTPException(
            status_code=503,
            detail="Pipeline not initialized"
        )
    
    try:
        kwargs = {}
        if request:
            if request.max_length:
                kwargs["max_length"] = request.max_length
            if request.min_length:
                kwargs["min_length"] = request.min_length
        
        result = pipeline.summarize(text, **kwargs)
        
        return {
            "status": "success",
            "original_words": result["original_word_count"],
            "summary_words": result["summary_word_count"],
            "compression_ratio": result["compression_ratio"],
            "summary": result["summary"]
        }
    
    except Exception as e:
        logger.error(f"Summarization API error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Summarization failed: {str(e)}"
        )


@app.post("/process")
async def process_audio(
    file: UploadFile = File(...),
    request: PipelineRequest = None,
    background_tasks: BackgroundTasks = None
):
    """
    Full pipeline: transcribe → summarize → insights.
    
    - **file**: Audio file to process
    - **save_results**: Whether to save results to file
    
    Returns complete pipeline results
    """
    if not pipeline:
        raise HTTPException(
            status_code=503,
            detail="Pipeline not initialized"
        )
    
    try:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
            content = await file.read()
            tmp.write(content)
            tmp_path = tmp.name
        
        try:
            kwargs = {}
            if request:
                kwargs["save_results"] = request.save_results
            
            result = pipeline.process_audio(tmp_path, **kwargs)
            
            # Schedule cleanup
            if background_tasks:
                background_tasks.add_task(Path(tmp_path).unlink)
            
            return {
                "status": "success",
                "audio_file": result["audio_file"],
                "transcription_words": result["transcription"]["word_count"],
                "summary_words": result["summary"]["summary_word_count"],
                "summary_compression": result["summary"]["compression_ratio"],
                "total_duration_seconds": result["total_duration_seconds"],
                "results_saved": "saved_files" in result,
                "full_result": result
            }
        
        finally:
            # Cleanup temp file
            Path(tmp_path).unlink(missing_ok=True)
    
    except Exception as e:
        logger.error(f"Pipeline API error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Pipeline failed: {str(e)}"
        )


@app.get("/")
async def root():
    """Root endpoint - API info."""
    return {
        "name": "AI Meeting Assistant API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "transcribe": "/transcribe",
            "summarize": "/summarize",
            "process": "/process"
        },
        "docs": "/docs"
    }


if __name__ == "__main__":
    import uvicorn
    
    config = settings.api
    uvicorn.run(
        "src.api.main:app",
        host=config.host,
        port=config.port,
        reload=config.reload,
        workers=config.workers
    )
