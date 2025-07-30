#!/bin/bash

# Development setup script for lakehouse monorepo
# This script sets up the shared package and development environment

set -e

echo "🚀 Setting up lakehouse development environment..."

# Check if we're in the right directory
if [ ! -f "Makefile" ]; then
    echo "❌ Error: Please run this script from the monorepo root directory"
    exit 1
fi

# Install shared package
echo "📦 Installing shared package..."
pip install -e shared/

# Install service dependencies
echo "📦 Installing catalog service dependencies..."
poetry -C services/catalog install

echo "📦 Installing explorer service dependencies..."
poetry -C services/explorer install

echo "✅ Development environment setup complete!"
echo ""
echo "You can now run:"
echo "  make catalog     # Run catalog service locally"
echo "  make explorer    # Run explorer service locally"
echo "  make up          # Run all services in Docker"
echo "  make docker-up   # Run all services in Docker (without rebuild)" 