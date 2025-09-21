-- Create admin user (PostgreSQL compatible syntax)
DO $$
BEGIN
   -- Check if user exists, if not create it
   IF NOT EXISTS (
      SELECT FROM pg_catalog.pg_roles 
      WHERE rolname = 'admin'
   ) THEN
      CREATE USER admin WITH PASSWORD 'password123' SUPERUSER CREATEDB;
   END IF;
END

$$;

-- Grant database privileges
GRANT ALL PRIVILEGES ON DATABASE crypto_streaming TO admin;

-- Connect to crypto_streaming database
\c crypto_streaming;

-- Grant schema privileges  
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO admin;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO admin;
GRANT ALL PRIVILEGES ON SCHEMA public TO admin;

-- Set default privileges for future objects
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO admin;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO admin;
