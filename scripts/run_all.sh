#!/bin/bash

# run_all.sh - Script to run all components of the crypto streaming pipeline

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}🚀 Starting Crypto Streaming Analytics Pipeline${NC}"
echo ""

# Function to print colored output
print_status() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    print_error "Docker is not running. Please start Docker Desktop first."
    exit 1
fi

# Check if required Python packages are installed
echo -e "${BLUE}📦 Checking Python dependencies...${NC}"
python3 -c "import kafka, psycopg2, requests, schedule" 2>/dev/null || {
    print_warning "Some Python packages are missing. Installing..."
    pip3 install kafka-python psycopg2-binary requests schedule
}

print_status "Python dependencies verified"

# Start Docker services
echo -e "${BLUE}🐳 Starting Docker services...${NC}"
cd docker
docker-compose up -d

# Wait for services to be ready
echo -e "${BLUE}⏳ Waiting for services to be ready...${NC}"
sleep 30

# Check if services are healthy
echo -e "${BLUE}🔍 Checking service health...${NC}"

# Check PostgreSQL
until docker exec crypto-postgres pg_isready -U admin -d crypto_streaming > /dev/null 2>&1; do
    echo "Waiting for PostgreSQL..."
    sleep 2
done
print_status "PostgreSQL is ready"

# Check Kafka
until docker exec crypto-kafka kafka-topics --bootstrap-server localhost:9092 --list > /dev/null 2>&1; do
    echo "Waiting for Kafka..."
    sleep 2
done
print_status "Kafka is ready"

# Create Kafka topics
echo -e "${BLUE}📨 Creating Kafka topics...${NC}"
docker exec crypto-kafka kafka-topics --create --bootstrap-server localhost:9092 --topic crypto-prices --partitions 3 --replication-factor 1 --if-not-exists
docker exec crypto-kafka kafka-topics --create --bootstrap-server localhost:9092 --topic crypto-alerts --partitions 1 --replication-factor 1 --if-not-exists

print_status "Kafka topics created"

# Go back to project root
cd ..

# Initialize database schema (if not already done)
echo -e "${BLUE}🗄️  Initializing database schema...${NC}"
docker exec -i crypto-postgres psql -U admin -d crypto_streaming < sql/schema.sql > /dev/null 2>&1 || {
    print_warning "Schema may already exist, continuing..."
}

print_status "Database schema ready"

# Create log directories
mkdir -p output/logs

# Start applications in background
echo -e "${BLUE}🎯 Starting applications...${NC}"

# Start Producer
echo "Starting Crypto Producer..."
python3 -m src.producer.crypto_producer > output/logs/producer.log 2>&1 &
PRODUCER_PID=$!
print_status "Producer started (PID: $PRODUCER_PID)"

# Wait a bit for producer to start
sleep 5

# Start Consumer
echo "Starting Crypto Consumer..."
python3 -m src.consumer.crypto_consumer > output/logs/consumer.log 2>&1 &
CONSUMER_PID=$!
print_status "Consumer started (PID: $CONSUMER_PID)"

# Wait a bit for consumer to start
sleep 5

# Start ETL Processor
echo "Starting ETL Processor..."
python3 -m src.etl.batch_processor > output/logs/etl.log 2>&1 &
ETL_PID=$!
print_status "ETL Processor started (PID: $ETL_PID)"

echo ""
echo -e "${GREEN}🎉 All services are running!${NC}"
echo ""
echo -e "${BLUE}📊 Access Points:${NC}"
echo "• Kafka UI: http://localhost:8080"
echo "• PgAdmin: http://localhost:5050 (admin@crypto.com / admin123)"
echo ""
echo -e "${BLUE}📋 Process IDs:${NC}"
echo "• Producer: $PRODUCER_PID"
echo "• Consumer: $CONSUMER_PID"
echo "• ETL: $ETL_PID"
echo ""
echo -e "${BLUE}📄 Log Files:${NC}"
echo "• Producer: output/logs/producer.log"
echo "• Consumer: output/logs/consumer.log"
echo "• ETL: output/logs/etl.log"
echo ""
echo -e "${YELLOW}💡 Useful Commands:${NC}"
echo "• View Producer logs: tail -f output/logs/producer.log"
echo "• View Consumer logs: tail -f output/logs/consumer.log"
echo "• View ETL logs: tail -f output/logs/etl.log"
echo "• Stop all services: ./scripts/stop_all.sh"
echo "• Check status: docker-compose -f docker/docker-compose.yml ps"
echo ""
echo -e "${GREEN}✨ Pipeline is ready for demonstration!${NC}"

# Create PID file for easy cleanup
echo "$PRODUCER_PID $CONSUMER_PID $ETL_PID" > output/pids.txt

# Keep script running and show live status
echo ""
echo -e "${BLUE}📈 Live Status (Ctrl+C to stop monitoring):${NC}"

trap 'echo ""; print_warning "Monitoring stopped. Services are still running."; exit 0' INT

while true; do
    echo -ne "\r$(date '+%H:%M:%S') - Producer: "
    if kill -0 $PRODUCER_PID 2>/dev/null; then
        echo -ne "${GREEN}Running${NC}"
    else
        echo -ne "${RED}Stopped${NC}"
    fi
    
    echo -ne " | Consumer: "
    if kill -0 $CONSUMER_PID 2>/dev/null; then
        echo -ne "${GREEN}Running${NC}"
    else
        echo -ne "${RED}Stopped${NC}"
    fi
    
    echo -ne " | ETL: "
    if kill -0 $ETL_PID 2>/dev/null; then
        echo -ne "${GREEN}Running${NC}"
    else
        echo -ne "${RED}Stopped${NC}"
    fi
    
    sleep 5
done
