# EasyMCP 🚀

> The easiest way to build production-ready MCP servers with dynamic OpenAPI integration

**EasyMCP** transforms any OpenAPI specification into a fully-functional Model Context Protocol (MCP) server with hot-reload, monitoring, and enterprise features out of the box.

## 🎯 Caratteristiche

- ✅ **OpenAPI Dinamico**: Carica e aggiorna specifiche OpenAPI al volo
- 🔄 **Hot Reload**: Monitoraggio automatico dei file OpenAPI con ricaricamento live
- 🛠️ **Tool MCP Integrati**: Gestione delle specifiche tramite tool nativi MCP
- 🚀 **FastMCP 2.0**: Utilizza l'ultima versione di FastMCP con parser OpenAPI ottimizzato
- 🎨 **Best Practice Python**: Configurato con uv, ruff, mypy e type hints completi
- 📦 **Dependency Management**: Gestione dipendenze moderna con uv
- 🧪 **Type Safety**: Type hints completi e validazione con Pydantic

## 📋 Requisiti

- Python 3.11+
- uv (package manager)

## 🚀 Installazione

### 1. Installa uv (se non già installato)

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# macOS con Homebrew
brew install uv
```

### 2. Clona e configura il progetto

```bash
cd /Users/federicoinzirillo/Developer/Projects/fastmcp

# Crea virtual environment e installa dipendenze
uv sync

# Installa anche le dipendenze di sviluppo
uv sync --dev
```

## 📖 Utilizzo

### Avvio del Server

```bash
# Attiva l'ambiente virtuale
source .venv/bin/activate

# Avvia il server
python -m src.main
```

Oppure con uv:

```bash
uv run python -m src.main
```

### Aggiungere Specifiche OpenAPI

Il server monitora automaticamente la directory `openapi_specs/` per nuove specifiche o modifiche.

**Metodo 1: File Locale**

Aggiungi un file `.yaml` o `.json` nella directory `openapi_specs/`:

```bash
cp my-api-spec.yaml openapi_specs/my-api.yaml
```

Il server caricherà automaticamente la nuova specifica!

**Metodo 2: URL Remoto**

Usa il tool MCP `load_openapi_spec`:

```python
# Tramite client MCP
result = await client.call_tool(
    "load_openapi_spec",
    arguments={
        "name": "petstore",
        "source": "https://petstore3.swagger.io/api/v3/openapi.json",
        "base_url": "https://petstore3.swagger.io/api/v3"
    }
)
```

## 🛠️ Tool MCP Disponibili

Il server espone i seguenti tool per la gestione dinamica:

### `load_openapi_spec`
Carica una nuova specifica OpenAPI da URL o file locale.

**Parametri:**
- `name` (str): Nome identificativo della specifica
- `source` (str): URL o path al file OpenAPI
- `base_url` (str, optional): URL base per le chiamate API

### `list_openapi_specs`
Elenca tutte le specifiche OpenAPI attualmente caricate.

### `get_openapi_spec_info`
Ottiene informazioni dettagliate su una specifica caricata.

**Parametri:**
- `name` (str): Nome della specifica

### `remove_openapi_spec`
Rimuove una specifica OpenAPI caricata.

**Parametri:**
- `name` (str): Nome della specifica da rimuovere

### `reload_all_specs`
Ricarica tutte le specifiche OpenAPI dalla directory.

## 🏗️ Struttura del Progetto

```
fastmcp/
├── src/
│   ├── __init__.py           # Package initialization
│   ├── main.py               # Entry point del server
│   ├── server.py             # Server MCP principale
│   └── openapi_manager.py    # Gestione specifiche OpenAPI
├── openapi_specs/
│   └── example.yaml          # Specifica OpenAPI di esempio
├── tests/                    # Test suite (da implementare)
├── pyproject.toml            # Configurazione progetto e dipendenze
├── .gitignore                # File da ignorare in git
└── README.md                 # Questa documentazione
```

## 🔧 Sviluppo

### Linting e Formatting

```bash
# Format del codice con ruff
uv run ruff format .

# Check linting
uv run ruff check .

# Fix automatico problemi linting
uv run ruff check --fix .
```

### Type Checking

```bash
uv run mypy src/
```

### Testing

```bash
uv run pytest
```

## 📝 Esempio: Specifica OpenAPI

Il progetto include un esempio funzionante in `openapi_specs/example.yaml` che usa JSONPlaceholder API per testare:

```yaml
openapi: 3.0.0
info:
  title: Example API
  version: 1.0.0
servers:
  - url: https://jsonplaceholder.typicode.com
paths:
  /posts:
    get:
      summary: Ottieni tutti i post
      # ... altre definizioni
```

## 🎨 Configurazione Ruff

Il progetto usa Ruff per linting e formatting con le seguenti regole:

- ✅ pycodestyle (E, W)
- ✅ pyflakes (F)
- ✅ isort (I)
- ✅ flake8-bugbear (B)
- ✅ flake8-comprehensions (C4)
- ✅ pyupgrade (UP)
- ✅ flake8-simplify (SIM)
- ✅ flake8-use-pathlib (PTH)

## 🚢 Deployment

### Claude Desktop

```bash
fastmcp install claude-desktop src/main.py \
  --name "Dynamic OpenAPI MCP" \
  --with httpx \
  --with pyyaml \
  --with watchdog \
  --with pydantic \
  --with fastmcp
```

### Cursor

```bash
fastmcp install cursor src/main.py \
  --name "Dynamic OpenAPI MCP" \
  --with httpx \
  --with pyyaml \
  --with watchdog \
  --with pydantic \
  --with fastmcp
```

### FastMCP Cloud

```bash
fastmcp deploy
```

## 🔐 Best Practice Implementate

1. **Type Safety**: Type hints completi + Pydantic per validazione
2. **Error Handling**: Gestione robusta degli errori con logging
3. **Async/Await**: Pattern async moderno per performance ottimali
4. **Context Managers**: Gestione risorse con context manager
5. **Logging Strutturato**: Logging configurabile per debugging
6. **File Watching**: Hot reload automatico senza restart
7. **Dependency Injection**: Architettura modulare e testabile
8. **Clean Code**: Rispetto PEP 8 e best practice Python

## 📚 Risorse

- [FastMCP Documentation](https://gofastmcp.com)
- [Model Context Protocol](https://modelcontextprotocol.io)
- [OpenAPI Specification](https://spec.openapis.org/oas/latest.html)
- [uv Documentation](https://docs.astral.sh/uv/)
- [Ruff Documentation](https://docs.astral.sh/ruff/)

## 📄 Licenza

MIT

## 🤝 Contributi

Contributi, issues e feature requests sono benvenuti!

---

Realizzato con ❤️ usando FastMCP 2.0
