#!/bin/bash

# TimeTracker Setup Script
# Automated installation and setup

echo "=================================================="
echo "  TimeTracker - Setup Script"
echo "=================================================="
echo ""

# Check Python version
echo "Checking Python version..."
if command -v python3 &>/dev/null; then
    PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
    echo "Found Python $PYTHON_VERSION"

    # Check if version is 3.7 or higher
    MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
    MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)

    if [ "$MAJOR" -lt 3 ] || ([ "$MAJOR" -eq 3 ] && [ "$MINOR" -lt 7 ]); then
        echo "ERROR: Python 3.7 or higher is required"
        exit 1
    fi
else
    echo "ERROR: Python 3 is not installed"
    exit 1
fi
echo ""

# Check pip
echo "Checking pip..."
if command -v pip3 &>/dev/null || command -v pip &>/dev/null; then
    echo "pip is installed"
else
    echo "ERROR: pip is not installed"
    exit 1
fi
echo ""

# Install dependencies
echo "Installing dependencies..."
pip3 install -r requirements.txt || pip install -r requirements.txt
echo ""

# Make main.py executable
echo "Setting permissions..."
chmod +x main.py
chmod +x demo.sh
echo ""

# Initialize database
echo "Initializing database..."
python3 main.py projects list > /dev/null 2>&1 || python main.py projects list > /dev/null 2>&1
echo "Database initialized with default categories"
echo ""

# Create alias suggestion
echo "=================================================="
echo "  Setup Complete!"
echo "=================================================="
echo ""
echo "To make it easier to use TimeTracker, add this alias to your shell:"
echo ""
echo "    alias tt='python3 $(pwd)/main.py'"
echo ""
echo "Add this line to your ~/.bashrc or ~/.zshrc, then run:"
echo "    source ~/.bashrc  (or source ~/.zshrc)"
echo ""
echo "Then you can use TimeTracker with just: tt <command>"
echo ""
echo "Examples:"
echo "    tt start \"My task\" --project \"My Project\" --category Development"
echo "    tt status"
echo "    tt stop"
echo "    tt summary today --chart"
echo ""
echo "For a full demo, run: ./demo.sh"
echo "For help, run: python3 main.py --help"
