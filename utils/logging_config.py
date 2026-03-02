"""
Logging configuration for the job agent.
Sets up both file and console logging with appropriate formatting.
"""
import os
import logging
import sys
from pathlib import Path
from datetime import datetime


def setup_logging(
    log_file: str = None,
    log_level: str = None,
    name: str = 'job_agent'
) -> logging.Logger:
    """Setup logging configuration.
    
    Args:
        log_file: Path to log file. If None, uses env var or default.
        log_level: Logging level. If None, uses env var or INFO.
        name: Logger name.
        
    Returns:
        Configured logger instance.
    """
    # Get configuration from environment or use defaults
    if log_file is None:
        log_file = os.environ.get('LOG_FILE', 'logs/job_agent.log')
    
    if log_level is None:
        log_level = os.environ.get('LOG_LEVEL', 'INFO')
    
    # Ensure log directory exists
    log_dir = os.path.dirname(log_file)
    if log_dir:
        os.makedirs(log_dir, exist_ok=True)
    
    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, log_level.upper()))
    
    # Remove existing handlers to avoid duplicates
    logger.handlers.clear()
    
    # Create formatters
    detailed_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    simple_formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%H:%M:%S'
    )
    
    # File handler (detailed)
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(detailed_formatter)
    logger.addHandler(file_handler)
    
    # Console handler (simple, INFO and above)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(simple_formatter)
    logger.addHandler(console_handler)
    
    # Log startup message
    logger.info(f"Logging initialized - Level: {log_level}, File: {log_file}")
    
    return logger


class RunLogger:
    """Context manager for logging a complete run with statistics."""
    
    def __init__(self, logger: logging.Logger, run_name: str):
        """Initialize run logger.
        
        Args:
            logger: Parent logger instance
            run_name: Name of the run (e.g., 'fetch', 'score')
        """
        self.logger = logger
        self.run_name = run_name
        self.start_time = None
        self.stats = {}
        
    def __enter__(self):
        """Start the run."""
        self.start_time = datetime.now()
        self.logger.info(f"{'='*60}")
        self.logger.info(f"Starting {self.run_name} run")
        self.logger.info(f"{'='*60}")
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """End the run and log statistics."""
        duration = (datetime.now() - self.start_time).total_seconds()
        
        if exc_type is not None:
            self.logger.error(f"{self.run_name} run FAILED after {duration:.2f}s")
            self.logger.error(f"Error: {exc_val}", exc_info=True)
        else:
            self.logger.info(f"{'='*60}")
            self.logger.info(f"{self.run_name} run completed in {duration:.2f}s")
            
            if self.stats:
                self.logger.info("Statistics:")
                for key, value in self.stats.items():
                    self.logger.info(f"  {key}: {value}")
            
            self.logger.info(f"{'='*60}")
        
        return False  # Don't suppress exceptions
    
    def add_stat(self, key: str, value):
        """Add a statistic to be logged at the end of the run."""
        self.stats[key] = value
    
    def log_progress(self, message: str, current: int = None, total: int = None):
        """Log progress message with optional current/total counter."""
        if current is not None and total is not None:
            percentage = (current / total * 100) if total > 0 else 0
            self.logger.info(f"{message} [{current}/{total} - {percentage:.1f}%]")
        else:
            self.logger.info(message)


# Singleton logger instance
_logger = None

def get_logger() -> logging.Logger:
    """Get or create the global logger instance."""
    global _logger
    if _logger is None:
        _logger = setup_logging()
    return _logger
