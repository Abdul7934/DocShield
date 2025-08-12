from __future__ import annotations

import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Optional

from app.config import BASE_DIR


class DocuShieldLogger:
    """Centralized logging for DocuShield application"""
    
    def __init__(self, name: str = "docushield"):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.INFO)
        
        # Create logs directory if it doesn't exist
        logs_dir = BASE_DIR / "logs"
        logs_dir.mkdir(exist_ok=True)
        
        # File handler for all logs
        log_file = logs_dir / f"{name}.log"
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.INFO)
        
        # Console handler for important logs
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.WARNING)
        
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        # Add handlers if not already added
        if not self.logger.handlers:
            self.logger.addHandler(file_handler)
            self.logger.addHandler(console_handler)
    
    def info(self, message: str, **kwargs) -> None:
        """Log info message"""
        self.logger.info(message, extra=kwargs)
    
    def warning(self, message: str, **kwargs) -> None:
        """Log warning message"""
        self.logger.warning(message, extra=kwargs)
    
    def error(self, message: str, **kwargs) -> None:
        """Log error message"""
        self.logger.error(message, extra=kwargs)
    
    def debug(self, message: str, **kwargs) -> None:
        """Log debug message"""
        self.logger.debug(message, extra=kwargs)
    
    def critical(self, message: str, **kwargs) -> None:
        """Log critical message"""
        self.logger.critical(message, extra=kwargs)


# Global logger instance
logger = DocuShieldLogger()


def log_user_action(action: str, user_id: Optional[int] = None, username: Optional[str] = None, **kwargs) -> None:
    """Log user actions with context"""
    context = {
        "action": action,
        "user_id": user_id,
        "username": username,
        **kwargs
    }
    logger.info(f"User action: {action}", **context)


def log_analysis_event(event: str, record_id: Optional[int] = None, file_name: Optional[str] = None, **kwargs) -> None:
    """Log analysis events with context"""
    context = {
        "event": event,
        "record_id": record_id,
        "file_name": file_name,
        **kwargs
    }
    logger.info(f"Analysis event: {event}", **context)


def log_security_event(event: str, ip_address: Optional[str] = None, **kwargs) -> None:
    """Log security-related events"""
    context = {
        "event": event,
        "ip_address": ip_address,
        **kwargs
    }
    logger.warning(f"Security event: {event}", **context)


def log_system_event(event: str, **kwargs) -> None:
    """Log system-level events"""
    context = {
        "event": event,
        **kwargs
    }
    logger.info(f"System event: {event}", **context) 