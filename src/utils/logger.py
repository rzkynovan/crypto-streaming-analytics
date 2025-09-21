import logging
import os
from datetime import datetime

def setup_logging(log_level='INFO', log_file=None):
    """Setup centralized logging configuration"""
    
    # Create logs directory if it doesn't exist
    if log_file:
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
    else:
        os.makedirs('output/logs', exist_ok=True)
        log_file = f'output/logs/crypto_streaming_{datetime.now().strftime("%Y%m%d")}.log'
    
    # Configure logging format
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Root logger
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, log_level.upper()))
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # File handler
    file_handler = logging.FileHandler(log_file)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    return logger

def get_logger(name):
    """Get logger for specific module"""
    return logging.getLogger(name)

class LoggingError(Exception):
    """Custom exception for logging errors"""
    pass
