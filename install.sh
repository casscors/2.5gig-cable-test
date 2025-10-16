#!/bin/bash
# Quick installation script for Cable Test CLI

echo "🔌 Cable Test CLI - Installation"
echo "================================"
echo ""

# Check if Homebrew is installed
if ! command -v brew &> /dev/null; then
    echo "❌ Homebrew is not installed."
    echo "Installing Homebrew..."
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
fi

# Check if iperf3 is installed
if ! command -v iperf3 &> /dev/null; then
    echo "📦 Installing iperf3..."
    brew install iperf3
else
    echo "✓ iperf3 is already installed"
fi

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3 and try again."
    exit 1
else
    echo "✓ Python 3 is installed"
fi

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment and install dependencies
echo "📦 Installing Python dependencies..."
source venv/bin/activate
pip install -r requirements.txt

# Make script executable
chmod +x cable_test.py

# Create wrapper script
cat > cable_test << 'EOF'
#!/bin/bash
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
source "$DIR/venv/bin/activate"
python3 "$DIR/cable_test.py" "$@"
EOF
chmod +x cable_test

echo ""
echo "✅ Installation complete!"
echo ""
echo "Usage:"
echo "  Server mode:  ./cable_test -s"
echo "  Client mode:  ./cable_test"
echo ""
echo "Or activate the virtual environment first:"
echo "  source venv/bin/activate"
echo "  ./cable_test.py -s"
echo ""
echo "Run './cable_test --help' for more options."

