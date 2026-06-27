#!/bin/bash

# SkillHub Startup Script for macOS/Linux

echo ""
echo "========================================"
echo "    SkillHub - Startup Script"
echo "========================================"
echo ""

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Apply migrations
echo "Applying database migrations..."
python manage.py migrate

# Create sample data if needed
echo "Running sample data population..."
python manage.py populate_data

# Start development server
echo ""
echo "========================================"
echo "    Starting Development Server"
echo "========================================"
echo ""
echo "Open your browser and visit: http://127.0.0.1:8000/"
echo "Admin Panel: http://127.0.0.1:8000/admin/"
echo ""
echo "Admin Credentials:"
echo "  Username: admin"
echo "  Password: admin123"
echo ""
echo "Test Accounts:"
echo "  Student - Username: student1, Password: student123"
echo "  Job Holder - Username: recruiter1, Password: recruiter123"
echo ""
echo "Press Ctrl+C to stop the server"
echo "========================================"
echo ""

python manage.py runserver
