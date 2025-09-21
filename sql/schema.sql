-- Enhanced database schema for crypto streaming analytics

-- Drop existing tables if they exist (for fresh setup)
DROP TABLE IF EXISTS crypto_alerts CASCADE;
DROP TABLE IF EXISTS crypto_aggregated CASCADE;
DROP TABLE IF EXISTS crypto_raw CASCADE;

-- Raw data table for storing real-time cryptocurrency data
CREATE TABLE crypto_raw (
    id SERIAL PRIMARY KEY,
    coin_id VARCHAR(50) NOT NULL,
    price_usd DECIMAL(20,8),
    price_idr DECIMAL(20,2),
    market_cap BIGINT,
    price_change_24h DECIMAL(10,4),
    timestamp TIMESTAMP NOT NULL,
    producer_id VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better performance
CREATE INDEX idx_crypto_raw_coin_timestamp ON crypto_raw(coin_id, timestamp);
CREATE INDEX idx_crypto_raw_timestamp ON crypto_raw(timestamp);
CREATE INDEX idx_crypto_raw_created_at ON crypto_raw(created_at);

-- Aggregated data table for ETL results
CREATE TABLE crypto_aggregated (
    id SERIAL PRIMARY KEY,
    coin_id VARCHAR(50) NOT NULL,
    avg_price_usd DECIMAL(20,8),
    max_price_usd DECIMAL(20,8),
    min_price_usd DECIMAL(20,8),
    volatility DECIMAL(10,4),
    volatility_percentage DECIMAL(10,2),
    volatility_level VARCHAR(20), -- HIGH, MEDIUM, LOW
    price_trend VARCHAR(20), -- STRONG_BULLISH, BULLISH, NEUTRAL, BEARISH, STRONG_BEARISH
    avg_price_change_24h DECIMAL(10,4),
    record_count INTEGER,
    price_range_usd DECIMAL(20,8),
    window_start TIMESTAMP NOT NULL,
    window_end TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for aggregated data
CREATE INDEX idx_crypto_agg_coin_window ON crypto_aggregated(coin_id, window_start, window_end);
CREATE INDEX idx_crypto_agg_window_start ON crypto_aggregated(window_start);
CREATE INDEX idx_crypto_agg_trend ON crypto_aggregated(price_trend);
CREATE INDEX idx_crypto_agg_volatility ON crypto_aggregated(volatility_level);

-- Alerts table for monitoring price movements
CREATE TABLE crypto_alerts (
    id SERIAL PRIMARY KEY,
    coin_id VARCHAR(50) NOT NULL,
    alert_type VARCHAR(30) NOT NULL, -- HIGH_VOLATILITY, STRONG_PUMP, STRONG_DUMP, VOLUME_SURGE
    current_price DECIMAL(20,8),
    threshold_value DECIMAL(20,8),
    percentage_change DECIMAL(10,4),
    message TEXT,
    timestamp TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_resolved BOOLEAN DEFAULT FALSE
);

-- Create indexes for alerts
CREATE INDEX idx_crypto_alerts_coin_type ON crypto_alerts(coin_id, alert_type);
CREATE INDEX idx_crypto_alerts_timestamp ON crypto_alerts(timestamp);
CREATE INDEX idx_crypto_alerts_resolved ON crypto_alerts(is_resolved);

-- Create useful views for analysis

-- View: Latest prices for each coin
CREATE OR REPLACE VIEW v_latest_prices AS
SELECT DISTINCT ON (coin_id) 
    coin_id,
    price_usd,
    price_idr,
    market_cap,
    price_change_24h,
    timestamp,
    created_at
FROM crypto_raw 
ORDER BY coin_id, timestamp DESC;

-- View: Hourly price aggregates
CREATE OR REPLACE VIEW v_hourly_aggregates AS
SELECT 
    coin_id,
    DATE_TRUNC('hour', timestamp) as hour,
    AVG(price_usd) as avg_price_usd,
    MAX(price_usd) as max_price_usd,
    MIN(price_usd) as min_price_usd,
    STDDEV(price_usd) as price_volatility,
    COUNT(*) as record_count,
    AVG(price_change_24h) as avg_24h_change
FROM crypto_raw
WHERE price_usd > 0
GROUP BY coin_id, DATE_TRUNC('hour', timestamp)
ORDER BY hour DESC, coin_id;

-- View: Daily summary statistics
CREATE OR REPLACE VIEW v_daily_summary AS
SELECT 
    coin_id,
    DATE(created_at) as date,
    COUNT(*) as total_records,
    AVG(price_usd) as avg_price_usd,
    MAX(price_usd) as max_price_usd,
    MIN(price_usd) as min_price_usd,
    (MAX(price_usd) - MIN(price_usd)) / AVG(price_usd) * 100 as daily_volatility_pct,
    FIRST_VALUE(price_usd) OVER (PARTITION BY coin_id, DATE(created_at) ORDER BY timestamp) as opening_price,
    LAST_VALUE(price_usd) OVER (PARTITION BY coin_id, DATE(created_at) ORDER BY timestamp ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING) as closing_price
FROM crypto_raw
WHERE price_usd > 0
GROUP BY coin_id, DATE(created_at), price_usd, timestamp
ORDER BY date DESC, coin_id;

-- View: Recent alerts summary
CREATE OR REPLACE VIEW v_recent_alerts AS
SELECT 
    coin_id,
    alert_type,
    COUNT(*) as alert_count,
    MAX(timestamp) as last_alert_time,
    AVG(percentage_change) as avg_percentage_change
FROM crypto_alerts
WHERE timestamp >= NOW() - INTERVAL '24 hours'
GROUP BY coin_id, alert_type
ORDER BY last_alert_time DESC;

-- View: Performance metrics
CREATE OR REPLACE VIEW v_performance_metrics AS
SELECT 
    coin_id,
    COUNT(DISTINCT DATE(timestamp)) as days_tracked,
    AVG(price_change_24h) as avg_daily_change,
    STDDEV(price_change_24h) as change_volatility,
    MAX(price_change_24h) as max_daily_gain,
    MIN(price_change_24h) as max_daily_loss,
    (COUNT(*) / EXTRACT(EPOCH FROM (MAX(timestamp) - MIN(timestamp))) * 3600) as avg_records_per_hour
FROM crypto_raw
WHERE price_change_24h IS NOT NULL
GROUP BY coin_id
ORDER BY avg_daily_change DESC;

-- Function to clean old data (keep last 30 days)
CREATE OR REPLACE FUNCTION clean_old_data()
RETURNS INTEGER AS $$
DECLARE
    deleted_count INTEGER := 0;
BEGIN
    -- Delete raw data older than 30 days
    DELETE FROM crypto_raw 
    WHERE created_at < NOW() - INTERVAL '30 days';
    
    GET DIAGNOSTICS deleted_count = ROW_COUNT;
    
    -- Delete aggregated data older than 90 days
    DELETE FROM crypto_aggregated 
    WHERE created_at < NOW() - INTERVAL '90 days';
    
    -- Delete resolved alerts older than 7 days
    DELETE FROM crypto_alerts 
    WHERE created_at < NOW() - INTERVAL '7 days' AND is_resolved = TRUE;
    
    RETURN deleted_count;
END;

$$ LANGUAGE plpgsql;

-- Insert some sample configuration data if needed
INSERT INTO crypto_raw (coin_id, price_usd, price_idr, market_cap, price_change_24h, timestamp, producer_id) 
VALUES 
    ('bitcoin', 45000.00, 675000000.00, 850000000000, 2.5, NOW() - INTERVAL '1 hour', 'sample-producer'),
    ('ethereum', 3200.00, 48000000.00, 380000000000, 1.8, NOW() - INTERVAL '1 hour', 'sample-producer'),
    ('binancecoin', 420.00, 6300000.00, 65000000000, -0.5, NOW() - INTERVAL '1 hour', 'sample-producer')
ON CONFLICT DO NOTHING;

-- Grant permissions (adjust as needed)
-- GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO admin;
-- GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO admin;
