import json
import time
import logging
from kafka import KafkaProducer
from datetime import datetime
from .data_fetcher import CoinGeckoFetcher, APIException
from config.kafka_config import KAFKA_CONFIG

class CryptoProducer:
    """Kafka producer for cryptocurrency data streaming"""
    
    def __init__(self):
        # Setup logging
        self.logger = logging.getLogger(__name__)
        
        # Initialize data fetcher
        self.fetcher = CoinGeckoFetcher()
        
        # Initialize Kafka producer
        self.producer = KafkaProducer(
            bootstrap_servers=KAFKA_CONFIG['bootstrap_servers'],
            value_serializer=lambda v: json.dumps(v, default=str).encode('utf-8'),
            **KAFKA_CONFIG['producer_config']
        )
        
        self.topic = KAFKA_CONFIG['topics']['crypto_prices']
        self.running = False
        
        self.logger.info("🚀 CryptoProducer initialized")
    
    def format_message(self, coin_id, coin_data):
        """Format cryptocurrency data into Kafka message"""
        return {
            'coin_id': coin_id,
            'price_usd': coin_data.get('usd'),
            'price_idr': coin_data.get('idr'),
            'market_cap_usd': coin_data.get('usd_market_cap'),
            'price_change_24h': coin_data.get('usd_24h_change'),
            'last_updated': coin_data.get('last_updated_at'),
            'timestamp': datetime.now().isoformat(),
            'producer_id': 'crypto-producer-01'
        }
    
    def send_message(self, message):
        """Send message to Kafka topic"""
        try:
            future = self.producer.send(self.topic, message)
            future.get(timeout=10)  # Block to ensure delivery
            
            coin_id = message.get('coin_id')
            price = message.get('price_usd')
            self.logger.info(f"📤 Sent {coin_id}: ${price}")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Failed to send message: {e}")
            return False
    
    def produce_batch(self):
        """Produce a batch of cryptocurrency data"""
        try:
            # Fetch data from CoinGecko
            crypto_data = self.fetcher.fetch_simple_price()
            
            if not crypto_data:
                self.logger.warning("⚠️ No data received from API")
                return 0
            
            # Send each coin's data to Kafka
            messages_sent = 0
            for coin_id, coin_data in crypto_data.items():
                message = self.format_message(coin_id, coin_data)
                
                if self.send_message(message):
                    messages_sent += 1
            
            self.logger.info(f"✅ Successfully sent {messages_sent}/{len(crypto_data)} messages")
            return messages_sent
            
        except APIException as e:
            self.logger.error(f"🔌 API Error: {e}")
            return 0
        except Exception as e:
            self.logger.error(f"💥 Unexpected error in produce_batch: {e}")
            return 0
    
    def run(self, fetch_interval=30):
        """Main producer loop"""
        self.logger.info(f"🎯 Starting producer with {fetch_interval}s interval")
        self.running = True
        
        try:
            while self.running:
                start_time = time.time()
                
                # Produce batch of messages
                messages_sent = self.produce_batch()
                
                # Calculate processing time
                processing_time = time.time() - start_time
                self.logger.debug(f"⏱️ Batch processing took {processing_time:.2f}s")
                
                # Sleep for remaining interval time
                sleep_time = max(0, fetch_interval - processing_time)
                if sleep_time > 0:
                    self.logger.info(f"⏳ Waiting {sleep_time:.1f}s before next fetch...")
                    time.sleep(sleep_time)
                
        except KeyboardInterrupt:
            self.logger.info("🛑 Producer stopped by user")
        except Exception as e:
            self.logger.error(f"💥 Producer crashed: {e}")
        finally:
            self.stop()
    
    def stop(self):
        """Stop the producer"""
        self.running = False
        if self.producer:
            self.producer.flush()
            self.producer.close()
        self.logger.info("👋 Producer stopped and cleaned up")

if __name__ == "__main__":
    from src.utils.logger import setup_logging
    
    # Setup logging
    setup_logging()
    
    # Create and run producer
    producer = CryptoProducer()
    producer.run()
