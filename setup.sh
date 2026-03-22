#!/bin/bash
# SmartBite Canteen — Setup Script
# Run this once to set everything up

echo ""
echo "╔══════════════════════════════════════════╗"
echo "║     SmartBite Canteen Management System  ║"
echo "║             Setup Script                 ║"
echo "╚══════════════════════════════════════════╝"
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required. Please install it first."
    exit 1
fi

echo "📦 Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "🗄️  Running database migrations..."
python manage.py makemigrations
python manage.py migrate

echo ""
echo "🌱 Seeding initial data..."
python manage.py seed_data

echo ""
echo "╔══════════════════════════════════════════╗"
echo "║  Setup Complete! Run the server with:    ║"
echo "║  python manage.py runserver              ║"
echo "║  Then open: http://127.0.0.1:8000        ║"
echo "╚══════════════════════════════════════════╝"
echo ""
