import logging
from src.utils.db_helper import DatabaseHelper

class DatabaseWriter:
    """Database writer for cryptocurrency data"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.db_helper = DatabaseHelper()
        
    def write_crypto_data(self, message):
        """Write cryptocurrency data to database"""
        try:
            # Validate message
            if not self._validate_message(message):
                return False
            
            # Insert into database
            rows_affected = self.db_helper.insert_crypto_raw(message)
            
            if rows_affected > 0:
                coin_id = message.get('coin_id')
                price = message.get('price_usd')
                self.logger.info(f"💾 Stored {coin_id}: ${price}")
                return True
            else:
                self.logger.warning("⚠️ No rows inserted")
                return False
                
        except Exception as e:
            self.logger.error(f"❌ Database write failed: {e}")
            return False
    
    def _validate_message(self, message):
        """Validate message data"""
        required_fields = ['coin_id', 'price_usd', 'timestamp']
        
        for field in required_fields:
            if field not in message or message[field] is None:
                self.logger.error(f"❌ Missing required field: {field}")
                return False
        
        # Validate price is positive number
        try:
            price = float(message['price_usd'])
            if price <= 0:
                self.logger.error(f"❌ Invalid price: {price}")
                return False
        except (ValueError, TypeError):
            self.logger.error(f"❌ Invalid price format: {message['price_usd']}")
            return False
        
        return True
    
    def get_stats(self):
        """Get database statistics"""
        try:
            query = """
            SELECT 
                COUNT(*) as total_records,
                COUNT(DISTINCT coin_id) as unique_coins,
                MAX(timestamp) as latest_timestamp,
                MIN(timestamp) as earliest_timestamp
            FROM crypto_raw
            """
            result = self.db_helper.execute_query(query, fetch=True)
            return result[0] if result else None
        except Exception as e:
            self.logger.error(f"❌ Failed to get stats: {e}")
            return None

class DatabaseError(Exception):
    """Database operation error"""
    pass
