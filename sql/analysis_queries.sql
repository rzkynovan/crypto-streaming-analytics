-- Analysis queries for crypto streaming data

-- 1. Latest cryptocurrency prices
SELECT 
    coin_id,
    price_usd,
    price_idr,
    price_change_24h,
    timestamp
FROM latest_prices
ORDER BY price_usd DESC;

-- 2. Top performing cryptocurrencies in the last hour
SELECT 
    coin_id,
    AVG(avg_price_usd) as avg_price,
    MAX(max_price_usd) as peak_price,
    AVG(volatility) as avg_volatility,
    price_trend,
    COUNT(*) as aggregation_count
FROM crypto_aggregated 
WHERE window_start >= NOW() - INTERVAL '1 hour'
GROUP BY coin_id, price_trend
ORDER BY avg_price DESC;

-- 3. Market volatility analysis
SELECT 
    coin_id,
    DATE_TRUNC('hour', window_start) as hour,
    AVG(volatility) as avg_volatility,
    MAX(max_price_usd) as peak_price,
    MIN(min_price_usd) as lowest_price,
    (MAX(max_price_usd) - MIN(min_price_usd)) / MIN(min_price_usd) * 100 as hourly_range_pct
FROM crypto_aggregated
WHERE window_start >= NOW() - INTERVAL '24 hours'
GROUP BY coin_id, DATE_TRUNC('hour', window_start)
ORDER BY hour DESC, avg_volatility DESC;

-- 4. Price trend analysis
SELECT 
    coin_id,
    price_trend,
    COUNT(*) as trend_count,
    AVG(avg_price_usd) as avg_price,
    AVG(volatility) as avg_volatility
FROM crypto_aggregated
WHERE window_start >= NOW() - INTERVAL '6 hours'
GROUP BY coin_id, price_trend
ORDER BY coin_id, price_trend;

-- 5. Alert analysis
SELECT 
    alert_type,
    COUNT(*) as alert_count,
    AVG(percentage_change) as avg_change,
    MAX(percentage_change) as max_change,
    MIN(percentage_change) as min_change
FROM crypto_alerts
WHERE timestamp >= NOW() - INTERVAL '24 hours'
GROUP BY alert_type
ORDER BY alert_count DESC;

-- 6. Recent significant price movements
SELECT 
    ca.coin_id,
    ca.alert_type,
    ca.current_price,
    ca.percentage_change,
    ca.message,
    ca.timestamp
FROM crypto_alerts ca
WHERE ca.timestamp >= NOW() - INTERVAL '2 hours'
ORDER BY ca.timestamp DESC, ABS(ca.percentage_change) DESC;

-- 7. Data ingestion statistics
SELECT 
    DATE_TRUNC('hour', timestamp) as hour,
    COUNT(*) as records_ingested,
    COUNT(DISTINCT coin_id) as unique_coins,
    AVG(price_usd) as avg_price_usd
FROM crypto_raw
WHERE timestamp >= NOW() - INTERVAL '24 hours'
GROUP BY DATE_TRUNC('hour', timestamp)
ORDER BY hour DESC;

-- 8. ETL processing efficiency
SELECT 
    DATE_TRUNC('hour', window_start) as processing_hour,
    COUNT(*) as batches_processed,
    SUM(record_count) as total_records_processed,
    AVG(record_count) as avg_records_per_batch,
    COUNT(DISTINCT coin_id) as coins_processed
FROM crypto_aggregated
WHERE window_start >= NOW() - INTERVAL '24 hours'
GROUP BY DATE_TRUNC('hour', window_start)
ORDER BY processing_hour DESC;

-- 9. Cryptocurrency correlation analysis (simplified)
WITH price_matrix AS (
    SELECT 
        window_start,
        coin_id,
        avg_price_usd
    FROM crypto_aggregated
    WHERE window_start >= NOW() - INTERVAL '6 hours'
)
SELECT 
    a.coin_id as coin_a,
    b.coin_id as coin_b,
    CORR(a.avg_price_usd, b.avg_price_usd) as price_correlation
FROM price_matrix a
JOIN price_matrix b ON a.window_start = b.window_start AND a.coin_id < b.coin_id
GROUP BY a.coin_id, b.coin_id
HAVING COUNT(*) > 5  -- Ensure sufficient data points
ORDER BY ABS(price_correlation) DESC;

-- 10. System health check
SELECT 
    'Raw Data' as table_name,
    COUNT(*) as record_count,
    MAX(timestamp) as latest_record,
    MIN(timestamp) as earliest_record,
    COUNT(DISTINCT coin_id) as unique_coins
FROM crypto_raw
WHERE timestamp >= NOW() - INTERVAL '1 hour'

UNION ALL

SELECT 
    'Aggregated Data' as table_name,
    COUNT(*) as record_count,
    MAX(window_end) as latest_record,
    MIN(window_start) as earliest_record,
    COUNT(DISTINCT coin_id) as unique_coins
FROM crypto_aggregated
WHERE window_start >= NOW() - INTERVAL '1 hour'

UNION ALL

SELECT 
    'Alerts' as table_name,
    COUNT(*) as record_count,
    MAX(timestamp) as latest_record,
    MIN(timestamp) as earliest_record,
    COUNT(DISTINCT coin_id) as unique_coins
FROM crypto_alerts
WHERE timestamp >= NOW() - INTERVAL '1 hour';
