  
#!/bin/bash

# AI Product Discovery App - Quick Setup Script
# This script helps you set up both backend and frontend

set -e  # Exit on error

echo "╔════════════════════════════════════════════════════════════╗"
echo "║   AI Product Discovery App - Quick Setup                   ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}➜ $1${NC}"
}

# Check prerequisites
print_info "Checking prerequisites..."

# Check Python
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
    print_success "Python found: $PYTHON_VERSION"
else
    print_error "Python 3 not found. Please install Python 3.10+"
    exit 1
fi

# Check Node.js
if command -v node &> /dev/null; then
    NODE_VERSION=$(node --version)
    print_success "Node.js found: $NODE_VERSION"
else
    print_error "Node.js not found. Please install Node.js 18+"
    exit 1
fi

# Check PostgreSQL
if command -v psql &> /dev/null; then
    PG_VERSION=$(psql --version | cut -d' ' -f3)
    print_success "PostgreSQL found: $PG_VERSION"
else
    print_error "PostgreSQL not found. Please install PostgreSQL 14+"
    exit 1
fi

echo ""
print_info "All prerequisites met!"
echo ""

# Setup Backend
echo "════════════════════════════════════════════════════════════"
echo "  BACKEND SETUP"
echo "════════════════════════════════════════════════════════════"
echo ""

cd backend

# Create virtual environment
print_info "Creating Python virtual environment..."
python3 -m venv venv
print_success "Virtual environment created"

# Activate virtual environment
print_info "Activating virtual environment..."
source venv/bin/activate || . venv/Scripts/activate
print_success "Virtual environment activated"

# Install Python dependencies
print_info "Installing Python dependencies..."
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt
print_success "Python dependencies installed"

# Setup environment file
if [ ! -f .env ]; then
    print_info "Creating .env file..."
    cp .env.example .env
    print_success ".env file created"
    echo ""
    print_info "⚠️  IMPORTANT: Edit backend/.env and add:"
    echo "   - DATABASE_URL (PostgreSQL connection string)"
    echo "   - SECRET_KEY (generate with: openssl rand -hex 32)"
    echo "   - OPENAI_API_KEY or ANTHROPIC_API_KEY"
    echo ""
else
    print_success ".env file already exists"
fi

# Create database
print_info "Creating PostgreSQL database..."
echo ""
read -p "Enter PostgreSQL username [postgres]: " PG_USER
PG_USER=${PG_USER:-postgres}

read -p "Enter database name [product_discovery]: " DB_NAME
DB_NAME=${DB_NAME:-product_discovery}

echo ""
print_info "Creating database '$DB_NAME'..."

# Try to create database (ignore error if exists)
createdb -U $PG_USER $DB_NAME 2>/dev/null && print_success "Database created" || print_info "Database may already exist"

cd ..

# Setup Frontend
echo ""
echo "════════════════════════════════════════════════════════════"
echo "  FRONTEND SETUP"
echo "════════════════════════════════════════════════════════════"
echo ""

cd frontend

# Install Node dependencies
print_info "Installing Node.js dependencies..."
npm install --silent
print_success "Node.js dependencies installed"

# Setup environment file
if [ ! -f .env ]; then
    print_info "Creating .env file..."
    echo "REACT_APP_API_URL=http://localhost:8000" > .env
    print_success ".env file created"
else
    print_success ".env file already exists"
fi

cd ..

# Final instructions
echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║   SETUP COMPLETE! 🎉                                       ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""
print_success "Backend and frontend setup completed!"
echo ""
echo "NEXT STEPS:"
echo ""
echo "1. Configure backend/.env with your settings:"
echo "   - DATABASE_URL=postgresql://user:pass@localhost:5432/product_discovery"
echo "   - SECRET_KEY=<generate with: openssl rand -hex 32>"
echo "   - OPENAI_API_KEY=<your key> or ANTHROPIC_API_KEY=<your key>"
echo ""
echo "2. Start the backend (Terminal 1):"
echo "   cd backend"
echo "   source venv/bin/activate  # On Windows: venv\\Scripts\\activate"
echo "   cd app"
echo "   python main.py"
echo ""
echo "3. Start the frontend (Terminal 2):"
echo "   cd frontend"
echo "   npm start"
echo ""
echo "4. Open your browser:"
echo "   http://localhost:3000"
echo ""
echo "API Documentation:"
echo "   http://localhost:8000/docs"
echo ""
print_info "Enjoy building with AI! 🚀"
echo ""