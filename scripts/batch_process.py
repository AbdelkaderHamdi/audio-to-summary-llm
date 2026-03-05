"""Batch processing script for multiple audio files."""

import argparse
import logging
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict, Any

from src.services.pipeline_orchestrator import PipelineOrchestrator
from src.utils.logger import get_logger, configure_logging
from src.utils.file_handlers import list_audio_files


logger = get_logger(__name__)


def process_single_file(
    audio_path: Path,
    pipeline: PipelineOrchestrator,
    output_dir: str
) -> Dict[str, Any]:
    """
    Process a single audio file.
    
    Args:
        audio_path: Path to audio file
        pipeline: Pipeline instance
        output_dir: Output directory
    
    Returns:
        Processing result
    """
    try:
        logger.info(f"Processing: {audio_path.name}")
        
        result = pipeline.process_audio(
            str(audio_path),
            output_dir=output_dir,
            save_results=True
        )
        
        result["status"] = "success"
        logger.info(f"✓ Completed: {audio_path.name}")
        
        return result
    
    except Exception as e:
        logger.error(f"✗ Failed: {audio_path.name} - {str(e)}")
        
        return {
            "audio_file": str(audio_path),
            "status": "failed",
            "error": str(e)
        }


def batch_process(
    input_dir: str = "data/input",
    output_dir: str = "data/output",
    max_workers: int = 2,
    device: str = "cuda"
) -> List[Dict[str, Any]]:
    """
    Batch process multiple audio files.
    
    Args:
        input_dir: Input directory with audio files
        output_dir: Output directory for results
        max_workers: Maximum number of parallel workers
        device: Device to use (cuda, cpu)
    
    Returns:
        List of processing results
    """
    # Find audio files
    audio_files = list_audio_files(input_dir)
    
    if not audio_files:
        logger.warning(f"No audio files found in {input_dir}")
        return []
    
    logger.info(f"Found {len(audio_files)} audio files")
    
    # Initialize pipeline
    pipeline = PipelineOrchestrator(device=device)
    
    results = []
    
    try:
        # Process files in parallel
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {
                executor.submit(
                    process_single_file,
                    audio_file,
                    pipeline,
                    output_dir
                ): audio_file
                for audio_file in audio_files
            }
            
            for future in as_completed(futures):
                result = future.result()
                results.append(result)
        
        # Print summary
        logger.info("\n" + "=" * 50)
        logger.info("BATCH PROCESSING SUMMARY")
        logger.info("=" * 50)
        
        successful = sum(1 for r in results if r.get("status") == "success")
        failed = sum(1 for r in results if r.get("status") == "failed")
        
        logger.info(f"Total files: {len(results)}")
        logger.info(f"Successful: {successful}")
        logger.info(f"Failed: {failed}")
        logger.info("=" * 50)
    
    finally:
        pipeline.cleanup()
    
    return results


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Batch process audio files through the AI pipeline"
    )
    
    parser.add_argument(
        "--input",
        type=str,
        default="data/input",
        help="Input directory with audio files"
    )
    parser.add_argument(
        "--output",
        type=str,
        default="data/output",
        help="Output directory for results"
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=2,
        help="Number of parallel workers"
    )
    parser.add_argument(
        "--device",
        type=str,
        choices=["cuda", "cpu"],
        default="cuda",
        help="Device to use"
    )
    parser.add_argument(
        "--log-level",
        type=str,
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        default="INFO",
        help="Logging level"
    )
    
    args = parser.parse_args()
    
    # Configure logging
    configure_logging(level=args.log_level)
    
    logger.info(f"Batch processing configuration:")
    logger.info(f"  Input dir: {args.input}")
    logger.info(f"  Output dir: {args.output}")
    logger.info(f"  Workers: {args.workers}")
    logger.info(f"  Device: {args.device}")
    
    # Run batch processing
    results = batch_process(
        input_dir=args.input,
        output_dir=args.output,
        max_workers=args.workers,
        device=args.device
    )
    
    return results


if __name__ == "__main__":
    main()
