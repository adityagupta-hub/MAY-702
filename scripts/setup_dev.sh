#!/bin/bash
# Development setup script

echo "RailYatriX Development Setup"
echo "============================="

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Setup environment
echo "Setting up environment..."
cp .env.example .env

# Create directories
mkdir -p uploads/id_proofs
mkdir -p exports
mkdir -p logs

echo ""
echo "✓ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Activate virtual environment: source venv/bin/activate"
echo "2. Start PostgreSQL and Redis"
echo "3. Run: python scripts/seed_db.py"
echo "4. Run: uvicorn app.main:app --reload"
