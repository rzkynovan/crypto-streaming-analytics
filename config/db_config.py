import os
DB_CONFIG = {
    'host': os.getenv('DB_HOST', '127.0.0.1'),
    'port': int(os.getenv('DB_PORT', '5432')),
    'database': os.getenv('DB_NAME', 'crypto_streaming'),
    'user': os.getenv('DB_USER', 'admin'),           # Match .env file
    'password': os.getenv('DB_PASSWORD', 'password123')  # Match .env file
}

TABLES = {
    'raw': 'crypto_raw',
    'aggregated': 'crypto_aggregated',
    'alerts': 'crypto_alerts'
}


# Pool configuration (terpisah)
POOL_CONFIG = {
    'min_connections': 1,
    'max_connections': 20
}

TABLES = {
    'raw': 'crypto_raw',
    'aggregated': 'crypto_aggregated',
    'alerts': 'crypto_alerts'
}
