"""File handling utilities."""

import json
from pathlib import Path
from typing import Any, Dict, Optional
from datetime import datetime


def save_output(
    result: Dict[str, Any],
    output_dir: str = "data/output"
) -> Dict[str, str]:
    """
    Save pipeline results to files.
    
    Args:
        result: Pipeline result dictionary
        output_dir: Output directory path
    
    Returns:
        Dictionary of saved file paths
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    # Generate filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_filename = f"pipeline_{timestamp}"
    
    saved_files = {}
    
    # Save full result as JSON
    full_result_file = output_path / f"{base_filename}_full.json"
    with open(full_result_file, 'w') as f:
        json.dump(result, f, indent=2)
    saved_files["full_result"] = str(full_result_file)
    
    # Save transcription separately
    if "transcription" in result:
        transcription_file = output_path / f"{base_filename}_transcription.txt"
        with open(transcription_file, 'w') as f:
            f.write(result["transcription"]["transcription"])
        saved_files["transcription"] = str(transcription_file)
    
    # Save summary separately
    if "summary" in result:
        summary_file = output_path / f"{base_filename}_summary.txt"
        with open(summary_file, 'w') as f:
            f.write(result["summary"]["summary"])
        saved_files["summary"] = str(summary_file)
    
    # Save insights separately
    if "insights" in result:
        insights_file = output_path / f"{base_filename}_insights.txt"
        with open(insights_file, 'w') as f:
            f.write(result["insights"]["insights"])
        saved_files["insights"] = str(insights_file)
    
    return saved_files


def load_audio(audio_path: str) -> Optional[Path]:
    """
    Validate and load audio file.
    
    Args:
        audio_path: Path to audio file
    
    Returns:
        Path object if file exists, None otherwise
    
    Raises:
        FileNotFoundError: If file doesn't exist
    """
    path = Path(audio_path)
    
    if not path.exists():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")
    
    # Validate audio extension
    valid_extensions = {".mp3", ".wav", ".m4a", ".flac", ".ogg", ".wma"}
    if path.suffix.lower() not in valid_extensions:
        raise ValueError(f"Unsupported audio format: {path.suffix}")
    
    return path


def create_output_structure(base_dir: str = "data") -> None:
    """
    Create standard output directory structure.
    
    Args:
        base_dir: Base directory path
    """
    directories = [
        Path(base_dir) / "input",
        Path(base_dir) / "output",
        Path(base_dir) / "cache",
        Path("logs")
    ]
    
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)


def list_audio_files(input_dir: str = "data/input") -> list:
    """
    List all audio files in directory.
    
    Args:
        input_dir: Input directory path
    
    Returns:
        List of audio file paths
    """
    input_path = Path(input_dir)
    
    if not input_path.exists():
        return []
    
    valid_extensions = {".mp3", ".wav", ".m4a", ".flac", ".ogg", ".wma"}
    audio_files = [
        f for f in input_path.iterdir()
        if f.is_file() and f.suffix.lower() in valid_extensions
    ]
    
    return sorted(audio_files)


if __name__ == "__main__":
    create_output_structure()
    print("Output structure created")
