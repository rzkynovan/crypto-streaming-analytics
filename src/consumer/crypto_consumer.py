import json
import logging
from kafka import KafkaConsumer
from .db_writer import DatabaseWriter
from config.kafka_config import KAFKA_CONFIG

class CryptoConsumer:
    """Kafka consumer for cryptocurrency data"""
    
    def __init__(self):
        # Setup logging
        self.logger = logging.getLogger(__name__)
        
        # Initialize database writer
        self.db_writer = DatabaseWriter()
        
        # Initialize Kafka consumer
        self.consumer = KafkaConsumer(
            KAFKA_CONFIG['topics']['crypto_prices'],
            bootstrap_servers=KAFKA_CONFIG['bootstrap_servers'],
            value_deserializer=lambda m: json.loads(m.decode('utf-8')),
            **KAFKA_CONFIG['consumer_config']
        )
        
        self.running = False
        self.messages_processed = 0
        self.messages_failed = 0
        
        self.logger.info("🚀 CryptoConsumer initialized")
    
    def process_message(self, message):
        """Process a single message"""
        try:
            # Log received message
            coin_id = message.value.get('coin_id', 'unknown')
            self.logger.debug(f"📨 Received message for {coin_id}")
            
            # Write to database
            success = self.db_writer.write_crypto_data(message.value)
            
            if success:
                self.messages_processed += 1
            else:
                self.messages_failed += 1
                
            return success
            
        except Exception as e:
            self.logger.error(f"💥 Message processing failed: {e}")
            self.messages_failed += 1
            return False
    
    def run(self):
        """Main consumer loop"""
        self.logger.info("🎯 Starting consumer loop...")
        self.running = True
        
        try:
            for message in self.consumer:
                if not self.running:
                    break
                
                # Process message
                self.process_message(message)
                
                # Log progress every 10 messages
                if (self.messages_processed + self.messages_failed) % 10 == 0:
                    total = self.messages_processed + self.messages_failed
                    success_rate = (self.messages_processed / total * 100) if total > 0 else 0
                    self.logger.info(f"📊 Processed: {self.messages_processed}, Failed: {self.messages_failed}, Success Rate: {success_rate:.1f}%")
                
        except KeyboardInterrupt:
            self.logger.info("🛑 Consumer stopped by user")
        except Exception as e:
            self.logger.error(f"💥 Consumer crashed: {e}")
        finally:
            self.stop()
    
    def stop(self):
        """Stop the consumer"""
        self.running = False
        if self.consumer:
            self.consumer.close()
        
        # Print final statistics
        total = self.messages_processed + self.messages_failed
        if total > 0:
            success_rate = (self.messages_processed / total) * 100
            self.logger.info(f"📊 Final Stats - Processed: {self.messages_processed}, Failed: {self.messages_failed}, Success Rate: {success_rate:.1f}%")
        
        self.logger.info("👋 Consumer stopped and cleaned up")

if __name__ == "__main__":
    from src.utils.logger import setup_logging
    
    # Setup logging
    setup_logging()
    
    # Create and run consumer
    consumer = CryptoConsumer()
    consumer.run()
