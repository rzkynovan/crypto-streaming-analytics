import os

KAFKA_CONFIG = {
    'bootstrap_servers': [os.getenv('KAFKA_BOOTSTRAP_SERVERS', 'localhost:9092')],
    'producer_config': {
        'acks': 'all',
        'retries': 3,
        'batch_size': 16384,
        'linger_ms': 10,
        'buffer_memory': 33554432
    },
    'consumer_config': {
        'group_id': 'crypto-consumer-group',
        'auto_offset_reset': 'latest',
        'enable_auto_commit': True,
        'auto_commit_interval_ms': 1000
    },
    'topics': {
        'crypto_prices': 'crypto-prices',
        'crypto_alerts': 'crypto-alerts'
    }
}
