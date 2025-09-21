import os

COINGECKO_CONFIG = {
    'base_url': 'https://api.coingecko.com/api/v3',
    'api_key': os.getenv('COINGECKO_API_KEY', ''),
    'rate_limit': 10,  # calls per minute for free tier
    'timeout': 30,
    'retry_attempts': 3,
    'coins': ['bitcoin', 'ethereum', 'binancecoin', 'cardano', 'solana', 'dogecoin'],
    'currencies': ['usd', 'idr']
}
