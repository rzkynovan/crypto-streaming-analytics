"""
Crypto Streaming Analytics Package
Real-time cryptocurrency data streaming and analytics platform
"""

__version__ = "1.0.0"
__author__ = "Crypto Analytics Team"

# Import main classes for easy access
from .producer.crypto_producer import CryptoProducer
from .consumer.crypto_consumer import CryptoConsumer
from .etl.batch_processor import BatchProcessor
from .utils.logger import get_logger

__all__ = [
    'CryptoProducer',
    'CryptoConsumer', 
    'BatchProcessor',
    'get_logger'
]
