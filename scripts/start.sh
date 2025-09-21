#!/bin/bash

echo "🚀 Starting Crypto Streaming Analytics Pipeline..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker Desktop first."
    exit 1
fi

# Start Docker services
echo "📦 Starting Docker services..."
cd docker && docker-compose up -d

# Wait for services to be healthy
echo "⏳ Waiting for services to be ready..."
sleep 45

# Check if services are running
echo "🔍 Checking service health..."
docker-compose ps

# Create Kafka topics
echo "📨 Creating Kafka topics..."
docker exec crypto-kafka kafka-topics --create --bootstrap-server localhost:9092 --topic crypto-prices --partitions 3 --replication-factor 1 --if-not-exists
docker exec crypto-kafka kafka-topics --create --bootstrap-server localhost:9092 --topic crypto-alerts --partitions 1 --replication-factor 1 --if-not-exists

# List created topics
echo "📋 Created topics:"
docker exec crypto-kafka kafka-topics --bootstrap-server localhost:9092 --list

echo ""
echo "✅ All services started successfully!"
echo ""
echo "🌐 Access Points:"
echo "   Kafka UI: http://localhost:8080"
echo "   PgAdmin: http://localhost:5050 (admin@crypto.com / admin123)"
echo ""
echo "🎯 To start applications:"
echo "   Producer: python3 -m src.producer.crypto_producer"
echo "   Consumer: python3 -m src.consumer.crypto_consumer" 
echo "   ETL: python3 -m src.etl.scheduler"
echo ""
echo "📊 Monitor logs: tail -f output/logs/*.log"
