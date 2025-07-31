#!/bin/bash

# Firestore Data Seeding Script Runner
# This script runs the Firestore seeding process for the Qualix platform

echo "🌱 Qualix Firestore Data Seeding"
echo "================================="
echo ""

# Check if we're in the backend directory
if [ ! -f "requirements.txt" ]; then
    echo "❌ Error: Please run this script from the backend directory"
    echo "   cd backend && ./scripts/run_seed.sh"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "⚠️  Virtual environment not found. Creating one..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📦 Installing dependencies..."
pip install -q firebase-admin python-dotenv

# Run the seeding script
echo "🚀 Starting data seeding process..."
echo ""
python3 scripts/seed_firestore_simple.py

echo ""
echo "✅ Seeding process completed!"
echo "🎯 You can now test your Qualix frontend with realistic data"
echo ""
echo "Next steps:"
echo "1. Start your backend: uvicorn app.main:app --reload --port 8000"
echo "2. Start your frontend: cd ../frontend && npm start"
echo "3. Login at http://localhost:3000 with your admin credentials"