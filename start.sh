#!/bin/bash
# Quick Start Script for Digital Twin Demo on Mac

set -e

echo "=================================="
echo "Digital Twin Demo - Quick Start"
echo "=================================="
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker Desktop."
    exit 1
fi

echo "✓ Docker is running"
echo ""

# Build containers
echo "📦 Building Docker containers..."
docker-compose build

echo ""
echo "✓ Build complete"
echo ""

# Start services
echo "🚀 Starting Digital Twin services..."
docker-compose up -d

echo ""
echo "✓ Services started"
echo ""

# Wait a moment for initialization
sleep 3

# Show logs
echo "📊 Showing logs (Ctrl+C to stop viewing)..."
echo ""
docker-compose logs -f orchestrator
