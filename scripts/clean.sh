#!/bin/bash

echo "🧹 Cleaning up Crypto Streaming Analytics..."

# Stop services first
echo "🛑 Stopping all services..."
./scripts/stop.sh

# Remove Docker containers and volumes
echo "🗑️ Removing Docker containers and volumes..."
cd docker && docker-compose down -v --remove-orphans

# Clean logs
echo "📝 Cleaning logs..."
rm -rf output/logs/*
mkdir -p output/logs
touch output/logs/.gitkeep

# Clean reports and exports
echo "📊 Cleaning reports and exports..."
rm -rf output/reports/*
rm -rf output/exports/*
mkdir -p output/reports output/exports
touch output/reports/.gitkeep output/exports/.gitkeep

# Remove Docker images (optional)
read -p "🐳 Remove Docker images? (y/n): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "🗑️ Removing Docker images..."
    docker rmi $(docker images | grep -E "(crypto-|confluent|postgres|pgadmin|provectuslabs)" | awk '{print $3}') 2>/dev/null || true
fi

# Clean Python cache
echo "🐍 Cleaning Python cache..."
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
find . -name "*.pyc" -delete 2>/dev/null || true

echo ""
echo "✅ Cleanup completed successfully!"
echo ""
echo "🚀 To start fresh:"
echo "   ./scripts/start.sh"
