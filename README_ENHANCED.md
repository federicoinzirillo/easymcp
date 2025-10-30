# Dynamic MCP OpenAPI Server 🚀

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastMCP 2.0](https://img.shields.io/badge/FastMCP-2.0-green.svg)](https://gofastmcp.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: ruff](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://github.com/astral-sh/ruff)

> 🔌 Turn any OpenAPI spec into MCP tools instantly. Dynamic loading, hot reload, zero config.

Un server MCP (Model Context Protocol) professionale che trasforma qualsiasi specifica OpenAPI in tool utilizzabili da LLM come Claude, con supporto per caricamento dinamico e hot reload.

## ✨ Highlights

- **🔄 Dynamic & Hot Reload** - Add/modify OpenAPI specs without restarting
- **🌐 Universal** - Works with any OpenAPI 3.0+ specification  
- **⚡ Zero Config** - Drop a YAML file, get instant MCP tools
- **🎯 Production Ready** - Type-safe, tested, documented
- **🛠️ Developer Friendly** - Modern Python tooling (uv, ruff, mypy)

## 🎬 Quick Demo

```bash
# 1. Install dependencies
uv sync --dev

# 2. Drop your OpenAPI spec
cp your-api.yaml openapi_specs/

# 3. Start server
python -m src.main

# 🎉 Your API is now available to Claude/Cursor!
```

## 🚀 Why This Project?

**Problem**: LLMs need structured ways to interact with APIs, but manually creating MCP tools for every endpoint is tedious.

**Solution**: This server automatically converts OpenAPI specifications into MCP tools, with:
- ✅ Hot reload when specs change
- ✅ Support for local files and remote URLs
- ✅ Runtime management tools
- ✅ Multiple API composition

**Use Cases**:
- 🧪 Test your API during development with LLM interactions
- 🔗 Connect multiple third-party APIs to Claude/Cursor
- 🏗️ Build AI agents that can use your REST APIs
- 📚 Explore public APIs interactively with AI assistants

## 📦 Features

### Core
- 🔌 **Dynamic OpenAPI Loading** - Load specs from files or URLs at runtime
- 🔄 **Hot Reload** - File system watcher auto-reloads changed specs
- 🛠️ **Management Tools** - MCP tools to load/remove/inspect specs
- 🎯 **FastMCP 2.0** - Built on latest MCP framework with optimized parser
- 🌐 **Multi-API** - Compose multiple OpenAPI specs in one server

### Developer Experience
- 🎨 **Modern Python** - Python 3.11+, type hints, async/await
- 📦 **uv Package Manager** - Fast, modern dependency management
- 🔍 **Ruff** - Lightning-fast linting and formatting
- ✅ **Type Safe** - Full mypy compatibility with Pydantic validation
- 🧪 **Tested** - pytest suite with examples
- 📖 **Well Documented** - README, QUICKSTART, ARCHITECTURE guides

### Production Ready
- ⚡ **Async I/O** - Non-blocking HTTP client with httpx
- 🔐 **Error Handling** - Robust error handling with structured logging
- 🎯 **Resource Management** - Context managers and proper cleanup
- 🐳 **Containerizable** - Easy Docker deployment (see below)
- 📊 **Observability** - Structured logging for monitoring

## 🎯 Caratteristiche

- ✅ **OpenAPI Dinamico**: Carica e aggiorna specifiche OpenAPI al volo
- 🔄 **Hot Reload**: Monitoraggio automatico dei file OpenAPI con ricaricamento live
- 🛠️ **Tool MCP Integrati**: Gestione delle specifiche tramite tool nativi MCP
- 🚀 **FastMCP 2.0**: Utilizza l'ultima versione di FastMCP con parser OpenAPI ottimizzato
- 🎨 **Best Practice Python**: Configurato con uv, ruff, mypy e type hints completi
- 📦 **Dependency Management**: Gestione dipendenze moderna con uv
- 🧪 **Type Safety**: Type hints completi e validazione con Pydantic

## 📋 Requirements

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) package manager

## ⚡ Quick Start

### Installation

```bash
# Install uv (if not already installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clone the repository
git clone <your-repo-url>
cd fastmcp

# Install dependencies
uv sync --dev
```

### Usage

```bash
# Start the server
python -m src.main

# Or use the dev script
python dev.py server
```

### Add Your First API

**Method 1: Local File**
```bash
# Copy your OpenAPI spec
cp my-api.yaml openapi_specs/
# The server auto-detects and loads it! 🎉
```

**Method 2: Remote URL**
```python
# Use the MCP tool
await client.call_tool(
    "load_openapi_spec",
    arguments={
        "name": "petstore",
        "source": "https://petstore3.swagger.io/api/v3/openapi.json"
    }
)
```

### Install in MCP Clients

**Claude Desktop:**
```bash
./install_claude.sh
```

**Cursor:**
```bash
./install_cursor.sh
```

## 🛠️ MCP Tools

The server exposes these management tools:

| Tool | Description |
|------|-------------|
| `load_openapi_spec` | Load OpenAPI spec from URL or file |
| `list_openapi_specs` | List all loaded specifications |
| `get_openapi_spec_info` | Get detailed info about a spec |
| `remove_openapi_spec` | Remove a loaded specification |
| `reload_all_specs` | Reload all specs from directory |

Plus, each OpenAPI endpoint becomes an MCP tool automatically!

## 📖 Documentation

- **[Quick Start Guide](QUICKSTART.md)** - Get started in 3 steps
- **[Architecture](ARCHITECTURE.md)** - Deep dive into design
- **[Project Summary](PROJECT_SUMMARY.md)** - Complete feature list

## 🏗️ Project Structure

```
fastmcp/
├── src/
│   ├── main.py               # Entry point
│   ├── server.py             # Main MCP server
│   └── openapi_manager.py    # OpenAPI spec management
├── openapi_specs/            # Drop OpenAPI specs here
│   └── example.yaml          # Example: JSONPlaceholder API
├── examples/
│   └── test_client.py        # Client usage example
├── tests/
│   └── test_openapi_manager.py
├── pyproject.toml            # Modern Python config
└── README.md                 # You are here
```

## 🔧 Development

```bash
# Run all checks
./verify_setup.sh

# Development commands
python dev.py server      # Start server
python dev.py test        # Run tests
python dev.py lint        # Check code
python dev.py format      # Format code
python dev.py typecheck   # Type checking

# Manual tools
uv run ruff format .      # Format
uv run ruff check .       # Lint
uv run mypy src/          # Type check
uv run pytest             # Test
```

## 🐳 Docker Deployment (Production)

See below for production setup with Docker and streamable HTTP.

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Run tests and linting
4. Submit a pull request

## 📄 License

MIT License - see [LICENSE](LICENSE) file

## 🌟 Show Your Support

If this project helps you, give it a ⭐️!

## 🙏 Acknowledgments

- Built with [FastMCP](https://gofastmcp.com)
- Powered by [uv](https://docs.astral.sh/uv/)
- Linted with [Ruff](https://docs.astral.sh/ruff/)

---

**Made with ❤️ for the MCP community**

[Report Bug](https://github.com/your-username/fastmcp/issues) · [Request Feature](https://github.com/your-username/fastmcp/issues) · [Documentation](https://github.com/your-username/fastmcp/wiki)
