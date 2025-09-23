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
        
        # Alert thresholds configuration (lowered for better detection)
        self.alert_config = {
            'price_change_threshold': 0.1,    # 0.1% price change
            'volatility_threshold': 0.01,     # 0.01% volatility
            'high_volatility_threshold': 1.0, # 1% for high volatility
        }
        
        self.logger.info("🚀 Enhanced BatchProcessor with SCHEMA-COMPLIANT Alerts initialized")
    
    def get_db_connection(self):
        """Create database connection"""
        try:
            conn = psycopg2.connect(**self.db_config)
            return conn
        except Exception as e:
            self.logger.error(f"❌ Database connection failed: {e}")
            return None
    
    def generate_price_alerts(self, conn, window_start, window_end):
        """Generate price alerts - FIXED untuk schema yang benar"""
        try:
            cursor = conn.cursor()
            
            # Simple approach: get data first, then insert manually
            cursor.execute("""
                SELECT coin_id, avg_price_usd, avg_price_change_24h 
                FROM crypto_aggregated 
                WHERE window_start = %s 
                  AND avg_price_change_24h IS NOT NULL
            """, (window_start,))
            
            aggregated_data = cursor.fetchall()
            alerts_created = 0
            
            for coin_id, current_price, price_change in aggregated_data:
                # Check if price change meets threshold
                if abs(price_change) >= self.alert_config['price_change_threshold']:
                    
                    alert_type = 'PRICE_SPIKE' if price_change > 0 else 'PRICE_DROP'
                    threshold_value = self.alert_config['price_change_threshold']
                    message = f"{coin_id} price {'increased' if price_change > 0 else 'decreased'} by {price_change:.2f}%"
                    
                    # Insert dengan semua fields yang sesuai schema
                    cursor.execute("""
                        INSERT INTO crypto_alerts (
                            coin_id, alert_type, current_price, threshold_value, 
                            percentage_change, message, timestamp
                        ) VALUES (%s, %s, %s, %s, %s, %s, NOW())
                    """, (
                        coin_id,
                        alert_type, 
                        current_price,
                        threshold_value,
                        price_change,
                        message
                    ))
                    alerts_created += 1
            
            if alerts_created > 0:
                self.logger.info(f"📢 Generated {alerts_created} price alerts")
            
            cursor.close()
            return alerts_created
            
        except Exception as e:
            self.logger.error(f"❌ Price alert generation failed: {e}")
            import traceback
            traceback.print_exc()
            return 0

    def generate_volatility_alerts(self, conn, window_start, window_end):
        """Generate volatility alerts - FIXED untuk schema yang benar"""
        try:
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT coin_id, avg_price_usd, volatility_percentage 
                FROM crypto_aggregated 
                WHERE window_start = %s 
                  AND volatility_percentage IS NOT NULL
            """, (window_start,))
            
            aggregated_data = cursor.fetchall()
            alerts_created = 0
            
            for coin_id, current_price, volatility in aggregated_data:
                # Check volatility threshold
                if volatility > self.alert_config['volatility_threshold']:
                    
                    # Determine alert type based on volatility level
                    if volatility >= self.alert_config['high_volatility_threshold']:
                        alert_type = 'HIGH_VOLATILITY'
                        threshold_value = self.alert_config['high_volatility_threshold']
                    else:
                        alert_type = 'VOLATILITY_DETECTED'
                        threshold_value = self.alert_config['volatility_threshold']
                    
                    message = f"{coin_id} showing {volatility:.3f}% volatility"
                    
                    cursor.execute("""
                        INSERT INTO crypto_alerts (
                            coin_id, alert_type, current_price, threshold_value,
                            percentage_change, message, timestamp
                        ) VALUES (%s, %s, %s, %s, %s, %s, NOW())
                    """, (
                        coin_id,
                        alert_type,
                        current_price, 
                        threshold_value,
                        volatility,
                        message
                    ))
                    alerts_created += 1
            
            if alerts_created > 0:
                self.logger.info(f"📊 Generated {alerts_created} volatility alerts")
            
            cursor.close()
            return alerts_created
            
        except Exception as e:
            self.logger.error(f"❌ Volatility alert generation failed: {e}")
            import traceback
            traceback.print_exc()
            return 0

    def generate_trend_alerts(self, conn, window_start, window_end):
        """Generate trend alerts - FIXED untuk schema yang benar"""
        try:
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT coin_id, avg_price_usd, price_trend, avg_price_change_24h 
                FROM crypto_aggregated 
                WHERE window_start = %s 
                  AND price_trend IS NOT NULL
            """, (window_start,))
            
            aggregated_data = cursor.fetchall()  
            alerts_created = 0
            
            for coin_id, current_price, price_trend, price_change in aggregated_data:
                # Generate alert for significant trends
                if price_trend in ['BULLISH', 'BEARISH', 'STRONG_BULLISH', 'STRONG_BEARISH']:
                    
                    alert_type = 'TREND_CHANGE'
                    message = f"{coin_id} trend is {price_trend} with {price_change:.2f}% change"
                    
                    cursor.execute("""
                        INSERT INTO crypto_alerts (
                            coin_id, alert_type, current_price, message, timestamp
                        ) VALUES (%s, %s, %s, %s, NOW())
                    """, (
                        coin_id,
                        alert_type,
                        current_price,
                        message
                    ))
                    alerts_created += 1
            
            if alerts_created > 0:
                self.logger.info(f"📈 Generated {alerts_created} trend alerts")
            
            cursor.close()
            return alerts_created
            
        except Exception as e:
            self.logger.error(f"❌ Trend alert generation failed: {e}")
            import traceback
            traceback.print_exc()
            return 0
    
    def run_etl_batch(self):
        """Run ETL batch process with SCHEMA-COMPLIANT Alerts"""
        start_time = time_module.time()
        
        window_end = datetime.now()
        window_start = window_end - timedelta(minutes=self.window_minutes)
        
        self.logger.info(f"🔄 Processing ETL + Alerts batch from {window_start.strftime('%H:%M:%S')} to {window_end.strftime('%H:%M:%S')}")
        
        conn = self.get_db_connection()
        if not conn:
            return False
        
        try:
            cursor = conn.cursor()
            
            # ✅ STEP 1: Check if this time window already processed (prevent duplicates)
            duplicate_check = """
            SELECT COUNT(*) FROM crypto_aggregated 
            WHERE window_start >= %s AND window_start < %s
            """
            cursor.execute(duplicate_check, (window_start, window_end))
            existing_count = cursor.fetchone()[0]
            
            if existing_count > 0:
                self.logger.warning(f"⚠️ Window {window_start.strftime('%H:%M:%S')} already processed ({existing_count} records). Skipping.")
                cursor.close()
                conn.close()
                return False
            
            # Check raw data availability
            check_query = "SELECT COUNT(*) FROM crypto_raw WHERE timestamp >= %s AND timestamp < %s"
            cursor.execute(check_query, (window_start, window_end))
            raw_count = cursor.fetchone()[0]
            
            if raw_count == 0:
                self.logger.warning("⚠️ No raw data found for processing")
                cursor.close()
                conn.close()
                return False
            
            self.logger.info(f"📤 Processing {raw_count} raw records")
            
            # ✅ STEP 2: Use EXACT time windows (fixed precision)
            window_start_rounded = window_start.replace(second=0, microsecond=0)
            window_end_rounded = window_end.replace(second=0, microsecond=0)
            
            # ✅ STEP 3: Run aggregation with ROUNDED timestamps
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
            
            cursor.execute(aggregation_query, (
                window_start_rounded, window_end_rounded, 
                window_start, window_end
            ))
            aggregations = cursor.rowcount
            conn.commit()
            
            self.logger.info(f"✅ Created {aggregations} aggregations for window {window_start_rounded.strftime('%H:%M')}")
            
            # ✅ STEP 4: Generate alerts with SCHEMA-COMPLIANT functions
            total_alerts = 0
            if aggregations > 0:
                total_alerts += self.generate_price_alerts(conn, window_start_rounded, window_end_rounded)
                total_alerts += self.generate_volatility_alerts(conn, window_start_rounded, window_end_rounded)
                total_alerts += self.generate_trend_alerts(conn, window_start_rounded, window_end_rounded)
                conn.commit()
            
            processing_time = time_module.time() - start_time
            self.logger.info(f"🎯 Batch completed in {processing_time:.2f}s: {aggregations} aggregations, {total_alerts} alerts")
            
            # ✅ STEP 5: Show sample results if alerts generated
            if total_alerts > 0:
                cursor.execute("""
                    SELECT coin_id, alert_type, ROUND(current_price, 2), 
                           ROUND(COALESCE(percentage_change, 0), 2),
                           to_char(timestamp, 'HH24:MI:SS') as alert_time
                    FROM crypto_alerts 
                    WHERE timestamp >= %s 
                    ORDER BY timestamp DESC LIMIT 3
                """, (window_start_rounded,))
                
                recent_alerts = cursor.fetchall()
                self.logger.info("🚨 Recent alerts:")
                for alert in recent_alerts:
                    coin, alert_type, price, change, alert_time = alert
                    self.logger.info(f"   {alert_time} - {coin}: {alert_type} (${price}, {change}%)")
            
            # ✅ STEP 6: Show aggregation summary
            cursor.execute("""
                SELECT coin_id, 
                       ROUND(avg_price_usd, 2) as avg_price,
                       ROUND(volatility_percentage, 3) as vol_pct,
                       price_trend
                FROM crypto_aggregated 
                WHERE window_start = %s 
                ORDER BY volatility_percentage DESC
            """, (window_start_rounded,))
            
            agg_summary = cursor.fetchall()
            self.logger.info("📊 Aggregation summary:")
            for summary in agg_summary[:3]:  # Show top 3
                coin, price, vol, trend = summary
                self.logger.info(f"   {coin}: ${price}, vol:{vol}%, {trend}")
            
            cursor.close()
            conn.close()
            return True
            
        except Exception as e:
            self.logger.error(f"❌ ETL + Alerts failed: {e}")
            import traceback
            traceback.print_exc()
            if conn:
                conn.rollback()
                conn.close()
            return False
    
    def start_scheduler(self):
        """Start the ETL + Alerts scheduler"""
        self.logger.info("⏰ Starting SCHEMA-COMPLIANT ETL + Alerts scheduler (every 3 minutes)...")
        
        # Schedule ETL to run every 3 minutes
        schedule.every(3).minutes.do(self.run_etl_batch)
        
        self.logger.info("🎯 Running initial SCHEMA-COMPLIANT ETL + Alerts batch...")
        self.run_etl_batch()
        
        try:
            while True:
                schedule.run_pending()
                time_module.sleep(1)
        except KeyboardInterrupt:
            self.logger.info("🛑 ETL + Alerts scheduler stopped by user")
        except Exception as e:
            self.logger.error(f"💥 Scheduler crashed: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    # Setup logging dengan format yang lebih detail
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('output/logs/etl.log'),
            logging.StreamHandler()
        ]
    )
    
    processor = BatchProcessor()
    processor.start_scheduler()
