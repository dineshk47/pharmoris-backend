#!/bin/bash

echo "🚀 Starting Document Search API"
echo "================================"

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "Docker is not running. Please start Docker first."
    exit 1
fi

# Start services
echo "📦 Building and starting services..."
docker-compose up --build -d

# Wait for services to be healthy
echo "⏳ Waiting for services to be ready..."
sleep 30

# Check service health
echo "🏥 Checking service health..."
docker-compose ps

# Test the API
echo "🧪 Running API tests..."
python3 test_api.py

echo ""
echo "✅ Setup complete!"
echo "🌐 API is running at: http://localhost:8000"
echo "📚 API docs at: http://localhost:8000/docs"
echo ""
echo "To stop services: docker-compose down"
echo "To view logs: docker-compose logs -f"