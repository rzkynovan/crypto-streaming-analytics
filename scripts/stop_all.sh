#!/bin/bash

# stop_all.sh - Script to stop all components of the crypto streaming pipeline

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}🛑 Stopping Crypto Streaming Analytics Pipeline${NC}"
echo ""

# Function to print colored output
print_status() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

# Stop Python applications
echo -e "${BLUE}🐍 Stopping Python applications...${NC}"

if [ -f "output/pids.txt" ]; then
    PIDS=$(cat output/pids.txt)
    for PID in $PIDS; do
        if kill -0 $PID 2>/dev/null; then
            kill $PID
            echo "Stopped process $PID"
        fi
    done
    rm output/pids.txt
    print_status "Python applications stopped"
else
    print_warning "PID file not found, trying to kill by process name..."
    pkill -f "crypto_producer" || true
    pkill -f "crypto_consumer" || true
    pkill -f "batch_processor" || true
    print_status "Attempted to stop Python applications"
fi

# Stop Docker services
echo -e "${BLUE}🐳 Stopping Docker services...${NC}"
cd docker
docker-compose down

print_status "Docker services stopped"

echo ""
echo -e "${GREEN}✅ All services stopped successfully!${NC}"
echo ""
echo -e "${BLUE}💡 To restart the pipeline:${NC}"
echo "  ./scripts/run_all.sh"
