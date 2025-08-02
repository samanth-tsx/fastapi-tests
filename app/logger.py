"""
Centralized logging configuration for the Book Management API.

This module provides:
- Structured logging to file with rotation
- Different log levels for different types of events
- Consistent log format with timestamp, level, logger name, and message
"""

import logging
import logging.handlers
import os
from pathlib import Path


def setup_logger(name: str = "book_api") -> logging.Logger:
    """
    Set up a structured logger with file rotation.
    
    Args:
        name: The name of the logger
        
    Returns:
        Configured logger instance
    """
    # Create logs directory if it doesn't exist
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    
    # Prevent duplicate handlers
    if logger.handlers:
        return logger
    
    # Create formatter
    formatter = logging.Formatter(
        fmt='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Create rotating file handler
    file_handler = logging.handlers.RotatingFileHandler(
        filename=log_dir / "app.txt",
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=5,
        encoding='utf-8'
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    
    # Create console handler for development
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    
    # Add handlers to logger
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger


# Create the main application logger
app_logger = setup_logger("book_api") 