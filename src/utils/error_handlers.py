"""Custom exceptions and error handlers."""

import functools
import logging
from typing import Callable, Any, Optional, Type


class AIAssistantException(Exception):
    """Base exception for AI Assistant."""
    pass


class AudioProcessingError(AIAssistantException):
    """Raised when audio processing fails."""
    pass


class TranscriptionError(AIAssistantException):
    """Raised when transcription fails."""
    pass


class SummarizationError(AIAssistantException):
    """Raised when summarization fails."""
    pass


class InsightGenerationError(AIAssistantException):
    """Raised when insight generation fails."""
    pass


class ModelLoadError(AIAssistantException):
    """Raised when model loading fails."""
    pass


class ValidationError(AIAssistantException):
    """Raised when input validation fails."""
    pass


def handle_errors(
    default_return: Any = None,
    exception_types: tuple = (Exception,),
    log_level: int = logging.ERROR,
    reraise: bool = False
) -> Callable:
    """
    Decorator for error handling with logging and optional re-raising.
    
    Args:
        default_return: Value to return on error
        exception_types: Tuple of exceptions to catch
        log_level: Logging level for error
        reraise: Whether to re-raise exception after logging
    
    Returns:
        Decorated function
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            logger = logging.getLogger(func.__module__)
            try:
                return func(*args, **kwargs)
            except exception_types as e:
                error_msg = f"{func.__name__} failed: {str(e)}"
                logger.log(log_level, error_msg)
                
                if reraise:
                    raise
                return default_return
        
        return wrapper
    return decorator


def validate_input(
    condition: bool,
    error_message: str,
    exception_type: Type[AIAssistantException] = ValidationError
) -> None:
    """
    Validate input and raise exception if condition fails.
    
    Args:
        condition: Condition to check
        error_message: Error message
        exception_type: Exception type to raise
    
    Raises:
        exception_type: If condition is False
    """
    if not condition:
        raise exception_type(error_message)
