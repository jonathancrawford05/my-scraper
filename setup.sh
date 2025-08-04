#!/bin/bash

# LinkedIn Scraper Setup Script

echo "🕷️ LinkedIn Scraper Setup"
echo "=========================="

# Check Python version
python_version=$(python3 --version 2>&1)
if [[ $? -eq 0 ]]; then
    echo "✅ Python found: $python_version"
else
    echo "❌ Python 3 is required but not found"
    exit 1
fi

# Check if pip is available
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is required but not found"
    exit 1
fi

echo "✅ pip3 found"

# Create virtual environment (optional)
read -p "🤔 Create virtual environment? (y/n): " create_venv
if [[ $create_venv == "y" || $create_venv == "Y" ]]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    
    echo "🔄 Activating virtual environment..."
    source venv/bin/activate
    
    echo "✅ Virtual environment created and activated"
    echo "💡 To activate later: source venv/bin/activate"
fi

# Install dependencies
echo "📚 Installing dependencies..."
pip3 install -r requirements.txt

if [[ $? -eq 0 ]]; then
    echo "✅ Dependencies installed successfully"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi

# Create environment file
if [[ ! -f .env ]]; then
    echo "⚙️ Creating environment configuration..."
    cp .env.example .env
    echo "✅ Created .env file from template"
    echo "💡 Edit .env to customize settings"
else
    echo "⚙️ .env file already exists"
fi

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p data/output
mkdir -p data/mock
mkdir -p logs

# Test installation
echo "🧪 Testing installation..."
python3 -c "import scrapy; print('✅ Scrapy installed')" || echo "❌ Scrapy installation failed"
python3 -c "from linkedin_extractor import extract_linkedin_profile; print('✅ LinkedIn extractor imported')" || echo "❌ LinkedIn extractor import failed"

# Run mock test
echo "🧪 Running mock test..."
python3 tests/test_extractor.py mock > /dev/null 2>&1
if [[ $? -eq 0 ]]; then
    echo "✅ Mock test passed"
else
    echo "⚠️ Mock test failed - check configuration"
fi

echo ""
echo "🎉 Setup complete!"
echo ""
echo "📖 Quick start:"
echo "   # Test with mock data"
echo "   python3 linkedin_extractor.py 'https://www.linkedin.com/in/test' --mock"
echo ""
echo "   # Run tests"
echo "   python3 -m pytest tests/"
echo ""
echo "   # Use Scrapy directly"
echo "   scrapy crawl linkedin_profile -a urls='https://www.linkedin.com/in/test'"
echo ""
echo "⚠️ Important: Use responsibly and comply with LinkedIn's ToS and applicable laws"
