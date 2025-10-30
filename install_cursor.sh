#!/bin/bash
# Script per installare il server MCP in Cursor

echo "🚀 Installing Dynamic OpenAPI MCP Server in Cursor..."

# Assicurati che uv sia installato
if ! command -v uv &> /dev/null; then
    echo "❌ uv is not installed. Please install it first:"
    echo "   curl -LsSf https://astral.sh/uv/install.sh | sh"
    exit 1
fi

# Ottieni il path assoluto dello script
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
SERVER_PATH="$SCRIPT_DIR/src/main.py"

# Installa il server
fastmcp install cursor "$SERVER_PATH" \
  --name "Dynamic OpenAPI MCP 🚀" \
  --with httpx \
  --with pyyaml \
  --with watchdog \
  --with pydantic \
  --with "fastmcp>=2.11.0"

echo "✅ Installation complete!"
echo ""
echo "Next steps:"
echo "1. Accept the installation in Cursor when prompted"
echo "2. The server will be available as 'Dynamic OpenAPI MCP 🚀'"
echo "3. Add OpenAPI specs to: $SCRIPT_DIR/openapi_specs/"
