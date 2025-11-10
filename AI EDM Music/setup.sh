#!/bin/bash
# Setup script for AI EDM Music Generator with Suno AI

echo "Setting up AI EDM Music Generator with Suno AI..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed. Please install Python 3.9 or higher."
    exit 1
fi

# Check Python version
python_version=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
required_version="3.9"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "Error: Python 3.9 or higher is required. Found: $python_version"
    exit 1
fi

echo "Python version: $python_version"

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Install Playwright browsers
echo "Installing Playwright browsers..."
playwright install chromium

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cat > .env << EOF
# Suno AI Credentials
SUNO_EMAIL=your_email@example.com
SUNO_PASSWORD=your_password

# Optional: Custom paths
TRACKS_DIR=tracks
METADATA_DIR=metadata

# Optional: Generation settings
DEFAULT_BPM=128
DEFAULT_GENRE=progressive house
MAX_RETRIES=3
REQUEST_DELAY=5

# Optional: Browser settings
HEADLESS=False
EOF
    echo "Please edit .env file and add your Suno AI credentials."
else
    echo ".env file already exists. Skipping creation."
fi

# Create directories
echo "Creating directories..."
mkdir -p tracks
mkdir -p metadata

echo "Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env file and add your Suno AI credentials"
echo "2. Activate the virtual environment: source venv/bin/activate"
echo "3. Run the application: python main.py --help"
echo ""
echo "For more information, see README.md"

