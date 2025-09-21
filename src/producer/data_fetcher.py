import requests
import logging
import time
from config.api_config import COINGECKO_CONFIG

class CoinGeckoFetcher:
    """CoinGecko API client for fetching cryptocurrency data"""
    
    def __init__(self):
        self.config = COINGECKO_CONFIG
        self.logger = logging.getLogger(__name__)
        self.last_request_time = 0
        
    def _rate_limit(self):
        """Implement rate limiting"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        min_interval = 60 / self.config['rate_limit']  # seconds between requests
        
        if time_since_last < min_interval:
            sleep_time = min_interval - time_since_last
            self.logger.debug(f"Rate limiting: sleeping {sleep_time:.2f}s")
            time.sleep(sleep_time)
        
        self.last_request_time = time.time()
    
    def fetch_simple_price(self):
        """Fetch simple price data from CoinGecko"""
        self._rate_limit()
        
        url = f"{self.config['base_url']}/simple/price"
        params = {
            'ids': ','.join(self.config['coins']),
            'vs_currencies': ','.join(self.config['currencies']),
            'include_market_cap': 'true',
            'include_24hr_change': 'true',
            'include_last_updated_at': 'true'
        }
        
        headers = {}
        if self.config['api_key']:
            headers['x-cg-demo-api-key'] = self.config['api_key']
        
        for attempt in range(self.config['retry_attempts']):
            try:
                self.logger.debug(f"Fetching data from CoinGecko (attempt {attempt + 1})")
                
                response = requests.get(
                    url, 
                    params=params, 
                    headers=headers,
                    timeout=self.config['timeout']
                )
                response.raise_for_status()
                
                data = response.json()
                self.logger.info(f"✅ Fetched data for {len(data)} coins")
                return data
                
            except requests.exceptions.RequestException as e:
                self.logger.warning(f"⚠️ Request failed (attempt {attempt + 1}): {e}")
                if attempt < self.config['retry_attempts'] - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                else:
                    raise APIException(f"Failed to fetch data after {self.config['retry_attempts']} attempts: {e}")
        
        return None
    
    def fetch_coin_list(self):
        """Fetch list of supported coins"""
        self._rate_limit()
        
        url = f"{self.config['base_url']}/coins/list"
        
        try:
            response = requests.get(url, timeout=self.config['timeout'])
            response.raise_for_status()
            return response.json()
        except Exception as e:
            raise APIException(f"Failed to fetch coin list: {e}")

class APIException(Exception):
    """Custom exception for API errors"""
    pass
