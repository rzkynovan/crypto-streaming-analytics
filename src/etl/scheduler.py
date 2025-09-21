import schedule
import time
import logging
from datetime import datetime
from .batch_processor import BatchProcessor

class ETLScheduler:
    """Scheduler for ETL batch processing jobs"""
    
    def __init__(self, interval_minutes=3):
        self.logger = logging.getLogger(__name__)
        self.processor = BatchProcessor()
        self.interval_minutes = interval_minutes
        self.running = False
        self.job_count = 0
        
        # Schedule the ETL job
        schedule.every(interval_minutes).minutes.do(self._run_etl_job)
        
        self.logger.info(f"🕐 ETL Scheduler initialized with {interval_minutes}-minute intervals")
    
    def _run_etl_job(self):
        """Execute ETL job"""
        job_start_time = time.time()
        self.job_count += 1
        
        self.logger.info(f"🚀 Starting ETL job #{self.job_count} at {datetime.now()}")
        
        try:
            # Run aggregation
            rows_processed = self.processor.aggregate_crypto_data(self.interval_minutes)
            
            # Cleanup old data every 10th job (approximately every 30 minutes)
            if self.job_count % 10 == 0:
                self.logger.info("🗑️ Running periodic cleanup...")
                self.processor.cleanup_old_data()
            
            # Calculate job duration
            job_duration = time.time() - job_start_time
            
            self.logger.info(f"✅ ETL job #{self.job_count} completed in {job_duration:.2f}s, processed {rows_processed} aggregations")
            
            # Log aggregation statistics every 5th job
            if self.job_count % 5 == 0:
                self._log_stats()
            
        except Exception as e:
            job_duration = time.time() - job_start_time
            self.logger.error(f"❌ ETL job #{self.job_count} failed after {job_duration:.2f}s: {e}")
    
    def _log_stats(self):
        """Log aggregation statistics"""
        try:
            stats = self.processor.get_aggregation_stats()
            if stats:
                self.logger.info(f"📊 Aggregation Stats - Total: {stats['total_aggregations']}, "
                               f"Coins: {stats['unique_coins']}, "
                               f"Avg Records/Window: {stats['avg_records_per_window']:.1f}")
        except Exception as e:
            self.logger.error(f"❌ Failed to log stats: {e}")
    
    def run(self):
        """Start the scheduler"""
        self.logger.info("🎯 Starting ETL scheduler...")
        self.running = True
        
        try:
            # Run initial job
            self.logger.info("🔄 Running initial ETL job...")
            self._run_etl_job()
            
            # Start scheduler loop
            while self.running:
                schedule.run_pending()
                time.sleep(1)
                
        except KeyboardInterrupt:
            self.logger.info("🛑 ETL scheduler stopped by user")
        except Exception as e:
            self.logger.error(f"💥 ETL scheduler crashed: {e}")
        finally:
            self.stop()
    
    def stop(self):
        """Stop the scheduler"""
        self.running = False
        schedule.clear()
        
        self.logger.info(f"👋 ETL scheduler stopped after {self.job_count} jobs")
    
    def get_next_run_time(self):
        """Get next scheduled run time"""
        jobs = schedule.get_jobs()
        if jobs:
            return jobs[0].next_run
        return None

if __name__ == "__main__":
    from src.utils.logger import setup_logging
    
    # Setup logging
    setup_logging()
    
    # Create and run scheduler
    scheduler = ETLScheduler(interval_minutes=3)
    scheduler.run()
