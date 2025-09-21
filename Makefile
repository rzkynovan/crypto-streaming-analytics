.PHONY: setup start stop clean test docs install

# Setup project environment
setup:
	@echo "🔧 Setting up project environment..."
	pip3 install -r requirements.txt
	chmod +x scripts/*.sh
	mkdir -p output/logs output/reports output/exports

# Install dependencies
install:
	@echo "📦 Installing Python dependencies..."
	pip3 install -r requirements.txt

# Start all services
start:
	@echo "🚀 Starting services..."
	./scripts/start.sh

# Stop all services
stop:
	@echo "🛑 Stopping services..."
	./scripts/stop.sh

# Clean up containers and volumes
clean:
	@echo "🧹 Cleaning up..."
	./scripts/clean.sh

# Run tests
test:
	@echo "🧪 Running tests..."
	python3 -m pytest tests/ -v --cov=src

# Show project status
status:
	@echo "📊 Project Status:"
	docker-compose -f docker/docker-compose.yml ps

# View logs
logs:
	@tail -f output/logs/application.log

# Development setup
dev-setup: setup
	@echo "🔨 Development setup complete!"
	@echo "Next steps:"
	@echo "1. Configure .env file"
	@echo "2. Run 'make start'"
	@echo "3. Run applications manually or use provided scripts"

# Quick start for development
dev-start: start
	@echo "🎯 Starting development environment..."
	@echo "Kafka UI: http://localhost:8080"
	@echo "PgAdmin: http://localhost:5050"
