# test_complete_connection.py
import psycopg2

def test_database_complete():
    """Complete database functionality test"""
    try:
        print("🔗 Connecting to database...")
        conn = psycopg2.connect(
            host='127.0.0.1',
            port=5432,
            database='crypto_streaming',
            user='admin',
            password='password123'
        )
        
        cursor = conn.cursor()
        
        # Test 1: Basic connection
        cursor.execute("SELECT current_user, current_database();")
        user_db = cursor.fetchone()
        print(f"✅ Connected as user: {user_db[0]} to database: {user_db[1]}")
        
        # Test 2: Check tables
        cursor.execute("""
            SELECT table_name FROM information_schema.tables 
            WHERE table_schema = 'public' AND table_type = 'BASE TABLE'
            ORDER BY table_name;
        """)
        tables = [row[0] for row in cursor.fetchall()]
        print(f"📊 Available tables: {tables}")
        
        # Test 3: Test insert permission
        cursor.execute("""
            INSERT INTO crypto_raw (coin_id, price_usd, timestamp, producer_id) 
            VALUES ('test_coin', 100.50, NOW(), 'connection_test')
            ON CONFLICT DO NOTHING;
        """)
        conn.commit()
        print("✅ Insert test successful")
        
        # Test 4: Test select
        cursor.execute("SELECT COUNT(*) FROM crypto_raw WHERE producer_id = 'connection_test';")
        count = cursor.fetchone()[0]
        print(f"📈 Test records found: {count}")
        
        # Test 5: Test aggregation table
        cursor.execute("SELECT COUNT(*) FROM crypto_aggregated;")
        agg_count = cursor.fetchone()[0]
        print(f"📊 Aggregation records: {agg_count}")
        
        cursor.close()
        conn.close()
        
        print("🎉 All database tests PASSED!")
        return True
        
    except Exception as e:
        print(f"❌ Database test FAILED: {e}")
        return False

if __name__ == "__main__":
    test_database_complete()
