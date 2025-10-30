#!/bin/bash
# Script per verificare che tutto sia configurato correttamente

echo "🔍 Verificando configurazione del progetto..."
echo ""

# Check Python version
echo "1. Checking Python version..."
python3 --version
if [ $? -ne 0 ]; then
    echo "❌ Python not found"
    exit 1
fi
echo "✅ Python OK"
echo ""

# Check uv
echo "2. Checking uv..."
uv --version
if [ $? -ne 0 ]; then
    echo "❌ uv not installed. Install with:"
    echo "   curl -LsSf https://astral.sh/uv/install.sh | sh"
    exit 1
fi
echo "✅ uv OK"
echo ""

# Check virtual environment
echo "3. Checking virtual environment..."
if [ -d ".venv" ]; then
    echo "✅ Virtual environment exists"
else
    echo "⚠️  Virtual environment not found. Creating..."
    uv sync --dev
fi
echo ""

# Check dependencies
echo "4. Checking dependencies..."
.venv/bin/python -c "import fastmcp; import httpx; import pyyaml; import watchdog; import pydantic" 2>/dev/null
if [ $? -eq 0 ]; then
    echo "✅ All dependencies installed"
else
    echo "⚠️  Dependencies missing. Installing..."
    uv sync --dev
fi
echo ""

# Check code quality
echo "5. Checking code quality..."
uv run ruff check src/ examples/ tests/ --quiet
if [ $? -eq 0 ]; then
    echo "✅ No linting errors"
else
    echo "⚠️  Linting errors found. Run: python dev.py lint"
fi
echo ""

# Check imports
echo "6. Checking module imports..."
.venv/bin/python -c "import src.openapi_manager; import src.server; import src.main" 2>/dev/null
if [ $? -eq 0 ]; then
    echo "✅ All modules import successfully"
else
    echo "❌ Import errors found"
    exit 1
fi
echo ""

# Check OpenAPI specs directory
echo "7. Checking OpenAPI specs directory..."
if [ -d "openapi_specs" ] && [ -f "openapi_specs/example.yaml" ]; then
    echo "✅ OpenAPI specs directory configured"
else
    echo "❌ OpenAPI specs directory not found"
    exit 1
fi
echo ""

# Summary
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ Project setup verification complete!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📚 Next steps:"
echo "   1. Start server:  python dev.py server"
echo "   2. Run tests:     python dev.py test"
echo "   3. Install MCP:   ./install_claude.sh"
echo ""
echo "📖 Documentation:"
echo "   • README.md       - Overview and installation"
echo "   • QUICKSTART.md   - Quick start guide"
echo "   • ARCHITECTURE.md - Architecture details"
echo ""
echo "🎉 Happy coding!"
