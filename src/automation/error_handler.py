"""
Error Handler & Logging
Artion Medical - Tender Intelligence System

Handles errors with retry logic and comprehensive logging.
"""

import logging
import logging.handlers
import os
import time
import traceback
from typing import Callable, Any
from functools import wraps


class LoggerSetup:
    """Configure logging for the application."""
    
    @staticmethod
    def setup(
        log_file: str = "./logs/app.log",
        level: str = "INFO",
        max_size_mb: int = 10,
        backup_count: int = 5
    ):
        """
        Setup logging configuration.
        
        Args:
            log_file: Path to log file
            level: Logging level (DEBUG, INFO, WARNING, ERROR)
            max_size_mb: Max size before rotation
            backup_count: Number of backup logs to keep
        """
        # Create logs directory if needed
        log_dir = os.path.dirname(log_file)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        # Configure root logger
        root_logger = logging.getLogger()
        root_logger.setLevel(getattr(logging, level))
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(getattr(logging, level))
        console_format = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(console_format)
        root_logger.addHandler(console_handler)
        
        # File handler with rotation
        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=max_size_mb * 1024 * 1024,
            backupCount=backup_count
        )
        file_handler.setLevel(getattr(logging, level))
        file_format = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s'
        )
        file_handler.setFormatter(file_format)
        root_logger.addHandler(file_handler)
        
        return root_logger


class RetryHandler:
    """Handles retry logic with exponential backoff."""
    
    @staticmethod
    def retry(
        max_attempts: int = 3,
        initial_delay: int = 1,
        backoff_factor: float = 2.0,
        exceptions: tuple = (Exception,)
    ):
        """
        Decorator for retry logic.
        
        Args:
            max_attempts: Maximum retry attempts
            initial_delay: Initial delay in seconds
            backoff_factor: Multiplier for exponential backoff
            exceptions: Exception types to catch
            
        Usage:
            @RetryHandler.retry(max_attempts=3, initial_delay=2)
            def my_function():
                pass
        """
        def decorator(func: Callable) -> Callable:
            @wraps(func)
            def wrapper(*args, **kwargs) -> Any:
                delay = initial_delay
                last_exception = None
                
                for attempt in range(1, max_attempts + 1):
                    try:
                        logging.debug(f"{func.__name__} (attempt {attempt}/{max_attempts})")
                        return func(*args, **kwargs)
                    
                    except exceptions as e:
                        last_exception = e
                        
                        if attempt < max_attempts:
                            logging.warning(
                                f"{func.__name__} failed (attempt {attempt}): {e}. "
                                f"Retrying in {delay}s..."
                            )
                            time.sleep(delay)
                            delay *= backoff_factor
                        else:
                            logging.error(
                                f"{func.__name__} failed after {max_attempts} attempts: {e}"
                            )
                
                # All attempts failed
                raise last_exception if last_exception else Exception(
                    f"{func.__name__} failed after {max_attempts} attempts"
                )
            
            return wrapper
        return decorator


class ErrorHandler:
    """Centralized error handling."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def handle_exception(
        self,
        exception: Exception,
        context: str = "",
        re_raise: bool = False
    ) -> bool:
        """
        Handle exception with logging and error reporting.
        
        Args:
            exception: The exception
            context: Context description
            re_raise: Whether to re-raise after handling
            
        Returns:
            True if handled, False otherwise
        """
        error_msg = f"Error occurred{f' in {context}' if context else ''}: {exception}"
        self.logger.error(error_msg)
        self.logger.debug(traceback.format_exc())
        
        if re_raise:
            raise exception
        
        return True
    
    def handle_critical(
        self,
        exception: Exception,
        context: str = "",
        alert_email: str = None
    ):
        """
        Handle critical errors with alerting.
        
        Args:
            exception: The exception
            context: Context description
            alert_email: Email to send alert to
        """
        error_msg = f"CRITICAL ERROR{f' in {context}' if context else ''}: {exception}"
        self.logger.critical(error_msg)
        self.logger.critical(traceback.format_exc())
        
        if alert_email:
            self._send_alert_email(error_msg, exception, alert_email)
    
    @staticmethod
    def _send_alert_email(subject: str, exception: Exception, recipient: str):
        """Send error alert email."""
        try:
            import smtplib
            from email.mime.text import MIMEText
            
            # This is a placeholder - implement with your email config
            logging.warning(f"Alert email to {recipient}: {subject}")
        except Exception as e:
            logging.warning(f"Failed to send alert email: {e}")
