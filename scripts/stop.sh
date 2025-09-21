#!/bin/bash

echo "🛑 Stopping Crypto Streaming Analytics Pipeline..."

# Stop Python applications
echo "⏹️ Stopping Python applications..."
pkill -f "crypto_producer" 2>/dev/null || true
pkill -f "crypto_consumer" 2>/dev/null || true
pkill -f "scheduler" 2>/dev/null || true

# Stop Docker services
echo "📦 Stopping Docker services..."
cd docker && docker-compose stop

echo "✅ All services stopped successfully!"
echo ""
echo "💡 To completely remove containers and volumes:"
echo "   ./scripts/clean.sh"
