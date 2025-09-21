import psycopg2
import logging
import schedule
import time as time_module  # ← FIX: Rename import to avoid conflict
from datetime import datetime, timedelta
from typing import Dict, List, Any

class BatchProcessor:
    def __init__(self):
        # Setup logging
        self.logger = logging.getLogger(__name__)
        
        # Database configuration
        self.db_config = {
            'host': '127.0.0.1',
            'port': 5432,
            'database': 'crypto_streaming',
            'user': 'admin',
            'password': 'password123'
        }

        self.window_minutes = 3
        
        # Alert thresholds configuration
        self.alert_config = {
            'price_spike_threshold': 3.0,     # 3% price increase (lebih sensitif)
            'price_drop_threshold': -3.0,     # 3% price decrease
            'high_volatility_threshold': 1.0,  # 1% volatility (lebih sensitif)
            'extreme_volatility_threshold': 3.0, # 3% volatility
        }
        
        self.logger.info("🚀 Enhanced BatchProcessor with Alerts initialized")
    
    def get_db_connection(self):
        """Create database connection"""
        try:
            conn = psycopg2.connect(**self.db_config)
            return conn
        except Exception as e:
            self.logger.error(f"❌ Database connection failed: {e}")
            return None
    
    def generate_price_alerts(self, conn, window_start, window_end):
        """Generate price-based alerts"""
        try:
            cursor = conn.cursor()
            
            price_alert_query = """
            INSERT INTO crypto_alerts (
                coin_id, alert_type, current_price, 
                threshold_value, percentage_change, message, timestamp
            )
            SELECT 
                coin_id,
                CASE 
                    WHEN avg_price_change_24h >= %s THEN 'PRICE_SPIKE'
                    WHEN avg_price_change_24h <= %s THEN 'PRICE_DROP'
                END as alert_type,
                avg_price_usd as current_price,
                CASE 
                    WHEN avg_price_change_24h >= %s THEN %s
                    WHEN avg_price_change_24h <= %s THEN %s
                END as threshold_value,
                avg_price_change_24h as percentage_change,
                CASE 
                    WHEN avg_price_change_24h >= %s THEN 
                        coin_id || ' price spiked by ' || ROUND(avg_price_change_24h, 2) || '%'
                    WHEN avg_price_change_24h <= %s THEN 
                        coin_id || ' price dropped by ' || ROUND(avg_price_change_24h, 2) || '%'
                END as message,
                NOW() as timestamp
            FROM crypto_aggregated 
            WHERE window_start = %s
              AND (avg_price_change_24h >= %s OR avg_price_change_24h <= %s)
            """
            
            threshold_high = self.alert_config['price_spike_threshold']
            threshold_low = self.alert_config['price_drop_threshold']
            
            cursor.execute(price_alert_query, (
                threshold_high, threshold_low,  # First CASE
                threshold_high, threshold_high, threshold_low, threshold_low,  # Threshold CASE
                threshold_high, threshold_low,  # Message CASE
                window_start,  # WHERE window_start
                threshold_high, threshold_low   # WHERE conditions
            ))
            
            price_alerts = cursor.rowcount
            if price_alerts > 0:
                self.logger.info(f"📢 Generated {price_alerts} price alerts")
            
            cursor.close()
            return price_alerts
            
        except Exception as e:
            self.logger.error(f"❌ Price alert generation failed: {e}")
            return 0
    
    def generate_volatility_alerts(self, conn, window_start, window_end):
        """Generate volatility-based alerts"""
        try:
            cursor = conn.cursor()
            
            volatility_alert_query = """
            INSERT INTO crypto_alerts (
                coin_id, alert_type, current_price, 
                threshold_value, percentage_change, message, timestamp
            )
            SELECT 
                coin_id,
                CASE 
                    WHEN volatility_percentage >= %s THEN 'EXTREME_VOLATILITY'
                    WHEN volatility_percentage >= %s THEN 'HIGH_VOLATILITY'
                END as alert_type,
                avg_price_usd as current_price,
                CASE 
                    WHEN volatility_percentage >= %s THEN %s
                    WHEN volatility_percentage >= %s THEN %s
                END as threshold_value,
                volatility_percentage as percentage_change,
                CASE 
                    WHEN volatility_percentage >= %s THEN 
                        coin_id || ' extreme volatility: ' || ROUND(volatility_percentage, 2) || '%'
                    WHEN volatility_percentage >= %s THEN 
                        coin_id || ' high volatility: ' || ROUND(volatility_percentage, 2) || '%'
                END as message,
                NOW() as timestamp
            FROM crypto_aggregated 
            WHERE window_start = %s
              AND volatility_percentage >= %s
            """
            
            extreme_threshold = self.alert_config['extreme_volatility_threshold']
            high_threshold = self.alert_config['high_volatility_threshold']
            
            cursor.execute(volatility_alert_query, (
                extreme_threshold, high_threshold,  # First CASE
                extreme_threshold, extreme_threshold, high_threshold, high_threshold,  # Threshold CASE
                extreme_threshold, high_threshold,  # Message CASE
                window_start,  # WHERE window_start
                high_threshold  # WHERE condition (minimum threshold)
            ))
            
            volatility_alerts = cursor.rowcount
            if volatility_alerts > 0:
                self.logger.info(f"📊 Generated {volatility_alerts} volatility alerts")
            
            cursor.close()
            return volatility_alerts
            
        except Exception as e:
            self.logger.error(f"❌ Volatility alert generation failed: {e}")
            return 0
    
    def generate_trend_alerts(self, conn, window_start, window_end):
        """Generate trend change alerts"""
        try:
            cursor = conn.cursor()
            
            trend_alert_query = """
            INSERT INTO crypto_alerts (
                coin_id, alert_type, current_price, message, timestamp
            )
            SELECT 
                coin_id,
                'TREND_CHANGE' as alert_type,
                avg_price_usd as current_price,
                coin_id || ' trend is now ' || price_trend || 
                ' (volatility: ' || ROUND(volatility_percentage, 1) || '%)' as message,
                NOW() as timestamp
            FROM crypto_aggregated 
            WHERE window_start = %s
              AND price_trend IN ('STRONG_BULLISH', 'STRONG_BEARISH')
            """
            
            cursor.execute(trend_alert_query, (window_start,))
            
            trend_alerts = cursor.rowcount
            if trend_alerts > 0:
                self.logger.info(f"📈 Generated {trend_alerts} trend alerts")
            
            cursor.close()
            return trend_alerts
            
        except Exception as e:
            self.logger.error(f"❌ Trend alert generation failed: {e}")
            return 0
    
    def run_etl_batch(self):
        """Run ETL batch process with Alerts"""
        start_time = time_module.time()  # ← FIX: Use renamed module
        
        window_end = datetime.now()
        window_start = window_end - timedelta(minutes=self.window_minutes)
        
        self.logger.info(f"🔄 Processing ETL + Alerts batch from {window_start.strftime('%H:%M:%S')} to {window_end.strftime('%H:%M:%S')}")
        
        conn = self.get_db_connection()
        if not conn:
            return False
        
        try:
            cursor = conn.cursor()
            
            # Check raw data
            check_query = "SELECT COUNT(*) FROM crypto_raw WHERE timestamp >= %s AND timestamp < %s"
            cursor.execute(check_query, (window_start, window_end))
            raw_count = cursor.fetchone()[0]
            
            if raw_count == 0:
                self.logger.warning("⚠️ No raw data found for processing")
                cursor.close()
                conn.close()
                return False
            
            self.logger.info(f"📤 Processing {raw_count} raw records")
            
            # Run aggregation
            aggregation_query = """
            INSERT INTO crypto_aggregated (
                coin_id, avg_price_usd, max_price_usd, min_price_usd, 
                volatility, volatility_percentage, volatility_level, price_trend, 
                avg_price_change_24h, record_count, price_range_usd, window_start, window_end
            )
            SELECT 
                coin_id,
                AVG(price_usd) as avg_price_usd,
                MAX(price_usd) as max_price_usd,
                MIN(price_usd) as min_price_usd,
                CASE WHEN COUNT(*) > 1 THEN COALESCE(STDDEV(price_usd), 0) ELSE 0 END as volatility,
                CASE 
                    WHEN COUNT(*) > 1 AND AVG(price_usd) > 0 THEN 
                        COALESCE((STDDEV(price_usd) / AVG(price_usd)) * 100, 0)
                    ELSE 0 
                END as volatility_percentage,
                CASE 
                    WHEN COUNT(*) <= 1 THEN 'STABLE'
                    WHEN COALESCE((STDDEV(price_usd) / NULLIF(AVG(price_usd), 0)) * 100, 0) < 0.5 THEN 'LOW'
                    WHEN COALESCE((STDDEV(price_usd) / NULLIF(AVG(price_usd), 0)) * 100, 0) < 2.0 THEN 'MEDIUM'
                    WHEN COALESCE((STDDEV(price_usd) / NULLIF(AVG(price_usd), 0)) * 100, 0) < 5.0 THEN 'HIGH'
                    ELSE 'EXTREME'
                END as volatility_level,
                CASE 
                    WHEN AVG(COALESCE(price_change_24h, 0)) > 5 THEN 'STRONG_BULLISH'
                    WHEN AVG(COALESCE(price_change_24h, 0)) > 2 THEN 'BULLISH'
                    WHEN AVG(COALESCE(price_change_24h, 0)) > -2 THEN 'NEUTRAL'
                    WHEN AVG(COALESCE(price_change_24h, 0)) > -5 THEN 'BEARISH'
                    ELSE 'STRONG_BEARISH'
                END as price_trend,
                AVG(COALESCE(price_change_24h, 0)) as avg_price_change_24h,
                COUNT(*) as record_count,
                COALESCE(MAX(price_usd) - MIN(price_usd), 0) as price_range_usd,
                %s as window_start,
                %s as window_end
            FROM crypto_raw 
            WHERE timestamp >= %s AND timestamp < %s AND price_usd IS NOT NULL
            GROUP BY coin_id HAVING COUNT(*) > 0
            """
            
            cursor.execute(aggregation_query, (window_start, window_end, window_start, window_end))
            aggregations = cursor.rowcount
            conn.commit()
            
            self.logger.info(f"✅ Created {aggregations} aggregations")
            
            # Generate alerts
            total_alerts = 0
            if aggregations > 0:
                total_alerts += self.generate_price_alerts(conn, window_start, window_end)
                total_alerts += self.generate_volatility_alerts(conn, window_start, window_end)
                total_alerts += self.generate_trend_alerts(conn, window_start, window_end)
                conn.commit()
            
            processing_time = time_module.time() - start_time  # ← FIX: Use renamed module
            self.logger.info(f"🎯 Batch completed in {processing_time:.2f}s: {aggregations} aggregations, {total_alerts} alerts")
            
            # Show sample results if alerts generated
            if total_alerts > 0:
                cursor.execute("""
                    SELECT coin_id, alert_type, ROUND(current_price, 2), 
                           ROUND(COALESCE(percentage_change, 0), 2),
                           to_char(timestamp, 'HH24:MI:SS') as alert_time
                    FROM crypto_alerts 
                    WHERE timestamp >= %s 
                    ORDER BY timestamp DESC LIMIT 3
                """, (window_start,))
                
                recent_alerts = cursor.fetchall()
                self.logger.info("🚨 Recent alerts:")
                for alert in recent_alerts:
                    coin, alert_type, price, change, alert_time = alert
                    self.logger.info(f"   {alert_time} - {coin}: {alert_type} (${price}, {change}%)")
            
            cursor.close()
            conn.close()
            return True
            
        except Exception as e:
            self.logger.error(f"❌ ETL + Alerts failed: {e}")
            if conn:
                conn.rollback()
                conn.close()
            return False
    
    def start_scheduler(self):
        """Start the ETL + Alerts scheduler"""
        self.logger.info("⏰ Starting ETL + Alerts scheduler (every 3 minutes)...")
        
        schedule.every(3).minutes.do(self.run_etl_batch)
        
        self.logger.info("🎯 Running initial ETL + Alerts batch...")
        self.run_etl_batch()
        
        try:
            while True:
                schedule.run_pending()
                time_module.sleep(1)  # ← FIX: Use renamed module
        except KeyboardInterrupt:
            self.logger.info("🛑 ETL + Alerts scheduler stopped by user")
        except Exception as e:
            self.logger.error(f"💥 Scheduler crashed: {e}")

if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    processor = BatchProcessor()
    processor.start_scheduler()
