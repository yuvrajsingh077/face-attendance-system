#!/bin/bash
# Face Authentication Attendance System - Setup Script

echo "================================================"
echo "Face Authentication Attendance System Setup"
echo "================================================"
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
required_version="3.8"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" = "$required_version" ]; then 
    echo "✓ Python $python_version detected"
else
    echo "✗ Error: Python 3.8+ required. Found: $python_version"
    exit 1
fi

echo ""
echo "Installing Python dependencies..."
echo "This may take several minutes..."
echo ""

# Install dependencies
pip3 install -r requirements.txt

if [ $? -eq 0 ]; then
    echo ""
    echo "✓ Dependencies installed successfully"
else
    echo ""
    echo "✗ Error installing dependencies"
    echo "If dlib installation failed, try:"
    echo "  - Linux: sudo apt-get install cmake python3-dev"
    echo "  - Mac: brew install cmake"
    echo "  - Windows: Install Visual C++ Build Tools"
    exit 1
fi

echo ""
echo "Creating directory structure..."

# Create directories
mkdir -p backend/data/faces
mkdir -p backend/data/attendance
mkdir -p backend/models

echo "✓ Directories created"

echo ""
echo "================================================"
echo "Setup Complete!"
echo "================================================"
echo ""
echo "To start the system:"
echo "  1. cd backend"
echo "  2. python app.py"
echo "  3. Open browser to http://localhost:5000"
echo ""
echo "For detailed documentation, see docs/DOCUMENTATION.md"
echo ""
