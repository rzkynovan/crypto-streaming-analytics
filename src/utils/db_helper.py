import psycopg2
import psycopg2.pool
import logging
from contextlib import contextmanager
from typing import List, Dict, Any, Optional

class DatabaseHelper:
    def __init__(self, db_config=None):
        """
        Initialize database helper with connection configuration
        """
        self.logger = logging.getLogger(__name__)
        
        # Default configuration (tanpa pool_size dan max_overflow)
        self.db_config = db_config or {
            'host': '127.0.0.1',
            'port': 5432,
            'database': 'crypto_streaming',
            'user': 'admin',           # Match .env
            'password': 'password123'  # Match .env
        }
        
        # Pool configuration (terpisah dari db_config)
        self.min_connections = 1
        self.max_connections = 20
        
        # Connection pool
        self.connection_pool = None
        
        self._initialize_pool()
    
    def _initialize_pool(self):
        """Initialize connection pool"""
        try:
            # Hanya pass db connection parameters, bukan pool parameters
            self.connection_pool = psycopg2.pool.ThreadedConnectionPool(
                self.min_connections,
                self.max_connections,
                **self.db_config  # Hanya host, port, database, user, password
            )
            self.logger.info(f"✅ Database connection pool initialized ({self.min_connections}-{self.max_connections} connections)")
        except Exception as e:
            self.logger.error(f"❌ Failed to initialize connection pool: {e}")
            raise ConnectionError(f"Database connection failed: {e}")
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        connection = None
        try:
            connection = self.connection_pool.getconn()
            if connection:
                yield connection
            else:
                raise ConnectionError("Failed to get database connection from pool")
        except Exception as e:
            if connection:
                connection.rollback()
            raise
        finally:
            if connection:
                self.connection_pool.putconn(connection)
    
    def insert_crypto_raw(self, data):
        """
        Insert cryptocurrency data into crypto_raw table
        This is the method that was missing!
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                insert_query = """
                INSERT INTO crypto_raw (
                    coin_id, price_usd, price_idr, market_cap, 
                    price_change_24h, timestamp, producer_id
                ) VALUES (
                    %(coin_id)s, %(price_usd)s, %(price_idr)s, 
                    %(market_cap_usd)s, %(price_change_24h)s, 
                    %(timestamp)s, %(producer_id)s
                )
                """
                
                cursor.execute(insert_query, data)
                conn.commit()
                rows_affected = cursor.rowcount
                cursor.close()
                
                self.logger.debug(f"💾 Inserted {rows_affected} row into crypto_raw")
                return rows_affected
                
        except Exception as e:
            self.logger.error(f"❌ Insert failed: {e}")
            return 0
    
    def execute_query(self, query: str, params: tuple = None) -> List[Dict[str, Any]]:
        """
        Execute SELECT query and return results as list of dictionaries
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, params)
                
                # Get column names
                columns = [desc[0] for desc in cursor.description] if cursor.description else []
                
                # Fetch results and convert to dictionaries
                results = []
                for row in cursor.fetchall():
                    results.append(dict(zip(columns, row)))
                
                cursor.close()
                self.logger.debug(f"📊 Query executed successfully, returned {len(results)} rows")
                return results
                
        except Exception as e:
            self.logger.error(f"❌ Query execution failed: {e}")
            raise QueryError(f"Query failed: {e}")
    
    def execute_insert(self, table: str, data: Dict[str, Any]) -> bool:
        """
        Insert single record into table
        """
        try:
            columns = list(data.keys())
            values = list(data.values())
            placeholders = ','.join(['%s'] * len(values))
            
            query = f"INSERT INTO {table} ({','.join(columns)}) VALUES ({placeholders})"
            
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, values)
                conn.commit()
                cursor.close()
                
                self.logger.debug(f"💾 Record inserted into {table}")
                return True
                
        except Exception as e:
            self.logger.error(f"❌ Insert failed for table {table}: {e}")
            return False
    
    def execute_batch_insert(self, table: str, data_list: List[Dict[str, Any]]) -> int:
        """
        Insert multiple records into table using batch operation
        """
        if not data_list:
            return 0
        
        try:
            # Get columns from first record
            columns = list(data_list[0].keys())
            placeholders = ','.join(['%s'] * len(columns))
            query = f"INSERT INTO {table} ({','.join(columns)}) VALUES ({placeholders})"
            
            # Prepare values for batch insert
            values_list = []
            for record in data_list:
                values_list.append([record.get(col) for col in columns])
            
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.executemany(query, values_list)
                rows_inserted = cursor.rowcount
                conn.commit()
                cursor.close()
                
                self.logger.info(f"💾 Batch insert completed: {rows_inserted} records into {table}")
                return rows_inserted
                
        except Exception as e:
            self.logger.error(f"❌ Batch insert failed for table {table}: {e}")
            return 0
    
    def get_latest_prices(self):
        """Get latest cryptocurrency prices"""
        query = """
        SELECT DISTINCT ON (coin_id) 
            coin_id, price_usd, price_idr, timestamp
        FROM crypto_raw 
        ORDER BY coin_id, timestamp DESC
        """
        return self.execute_query(query)
    
    def get_table_stats(self, table: str) -> Dict[str, Any]:
        """
        Get basic statistics about a table
        """
        try:
            stats_query = f"""
            SELECT 
                COUNT(*) as total_rows,
                MIN(created_at) as oldest_record,
                MAX(created_at) as newest_record
            FROM {table}
            """
            
            results = self.execute_query(stats_query)
            return results[0] if results else {}
            
        except Exception as e:
            self.logger.error(f"❌ Failed to get stats for table {table}: {e}")
            return {}
    
    def check_health(self) -> bool:
        """
        Check database connection health
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT 1")
                cursor.fetchone()
                cursor.close()
                
                self.logger.debug("💚 Database health check passed")
                return True
                
        except Exception as e:
            self.logger.error(f"💔 Database health check failed: {e}")
            return False
    
    def close_all_connections(self):
        """Close all connections in the pool"""
        if self.connection_pool:
            self.connection_pool.closeall()
            self.logger.info("🔌 All database connections closed")

class ConnectionError(Exception):
    """Exception raised for database connection errors"""
    pass

class QueryError(Exception):
    """Exception raised for database query errors"""
    pass
