# Architettura del Progetto

## 🏗️ Overview

Questo progetto implementa un server MCP (Model Context Protocol) che consente di caricare e utilizzare dinamicamente specifiche OpenAPI, convertendole automaticamente in tool MCP utilizzabili da LLM come Claude.

## 📐 Architettura dei Componenti

```
┌─────────────────────────────────────────────────────────────┐
│                      MCP Client                              │
│                   (Claude, Cursor, etc.)                     │
└──────────────────────┬──────────────────────────────────────┘
                       │ MCP Protocol (stdio/SSE/HTTP)
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              DynamicOpenAPIMCPServer                         │
│  ┌──────────────────────────────────────────────────────┐   │
│  │            Management Tools                          │   │
│  │  • load_openapi_spec                                 │   │
│  │  • list_openapi_specs                                │   │
│  │  • get_openapi_spec_info                             │   │
│  │  • remove_openapi_spec                               │   │
│  │  • reload_all_specs                                  │   │
│  └──────────────────────────────────────────────────────┘   │
│                       │                                      │
│  ┌──────────────────────────────────────────────────────┐   │
│  │          OpenAPIManager                              │   │
│  │  • Carica spec da file/URL                           │   │
│  │  • Cache delle specifiche                            │   │
│  │  • Validazione con Pydantic                          │   │
│  └──────────────────────────────────────────────────────┘   │
│                       │                                      │
│  ┌──────────────────────────────────────────────────────┐   │
│  │        FastMCP.from_openapi()                        │   │
│  │  • Parsing OpenAPI spec                              │   │
│  │  • Generazione tool MCP                              │   │
│  │  • Routing HTTP requests                             │   │
│  └──────────────────────────────────────────────────────┘   │
│                       │                                      │
│  ┌──────────────────────────────────────────────────────┐   │
│  │         File System Watcher                          │   │
│  │  • Monitora openapi_specs/                           │   │
│  │  • Hot reload automatico                             │   │
│  │  • Async task management                             │   │
│  └──────────────────────────────────────────────────────┘   │
└────────────────────┬────────────────────────────────────────┘
                     │ HTTP Requests
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                     External APIs                            │
│            (REST APIs definite da OpenAPI)                   │
└─────────────────────────────────────────────────────────────┘
```

## 🔍 Componenti Principali

### 1. DynamicOpenAPIMCPServer (`src/server.py`)

**Responsabilità:**
- Server MCP principale
- Gestione lifecycle (start/shutdown)
- Composizione di server MCP multipli
- File watching per hot reload
- Esposizione tool di management

**Caratteristiche chiave:**
- Pattern async/await per performance
- Context manager per resource cleanup
- Task tracking per evitare garbage collection
- Hot reload senza restart

### 2. OpenAPIManager (`src/openapi_manager.py`)

**Responsabilità:**
- Caricamento specifiche OpenAPI
- Supporto file locali e URL remoti
- Cache delle specifiche
- Validazione con Pydantic

**Caratteristiche chiave:**
- Type-safe con Pydantic models
- HTTP client con timeout
- Caching intelligente
- Error handling robusto

### 3. OpenAPIWatcher (`src/server.py`)

**Responsabilità:**
- Monitoraggio file system
- Rilevamento modifiche OpenAPI specs
- Trigger hot reload

**Caratteristiche chiave:**
- Watchdog per file monitoring
- Filtro per file .yaml/.yml/.json
- Async task scheduling

## 🔄 Flusso di Esecuzione

### Startup Sequence

```
1. main.py
   ↓
2. DynamicOpenAPIMCPServer.__init__()
   ├─ Inizializza OpenAPIManager
   ├─ Registra management tools
   └─ Setup file watcher
   ↓
3. server.start()
   ├─ Carica specs da openapi_specs/
   ├─ Crea FastMCP server per ogni spec
   ├─ Avvia file watcher
   └─ Server pronto
   ↓
4. mcp.run(transport="stdio")
   └─ Ascolta richieste MCP
```

### Loading OpenAPI Spec

```
1. load_openapi_spec tool chiamato
   ↓
2. OpenAPIManager.load_spec()
   ├─ Determina se URL o file
   ├─ Scarica/legge specifica
   ├─ Valida con Pydantic
   └─ Ritorna OpenAPISpec
   ↓
3. _create_mcp_from_spec()
   ├─ Crea HTTP client
   ├─ FastMCP.from_openapi()
   ├─ Parser OpenAPI sperimentale
   └─ Genera tool per ogni endpoint
   ↓
4. mcp.add_server()
   └─ Compone nel server principale
```

### Hot Reload Flow

```
1. File modificato in openapi_specs/
   ↓
2. OpenAPIWatcher rileva modifica
   ↓
3. asyncio.create_task(reload_specs)
   ├─ Task stored per evitare GC
   └─ Callback per cleanup
   ↓
4. reload_specs()
   ├─ Rimuove tutti i server esistenti
   ├─ Ricarica specs da directory
   └─ Ricrea server MCP
```

## 🎨 Design Patterns

### 1. Context Manager Pattern
```python
with OpenAPIManager() as manager:
    spec = manager.load_spec(...)
    # Cleanup automatico
```

### 2. Observer Pattern
```python
# Watcher osserva file system
# Notifica server per reload
OpenAPIWatcher → DynamicOpenAPIMCPServer
```

### 3. Composition Pattern
```python
# Server principale compone server OpenAPI
main_server.add_server(openapi_server)
```

### 4. Factory Pattern
```python
# FastMCP.from_openapi crea server da spec
server = FastMCP.from_openapi(spec_data)
```

## 🔒 Best Practice Implementate

### Type Safety
- Type hints completi su tutte le funzioni
- Pydantic models per validazione
- mypy per static type checking

### Error Handling
```python
try:
    spec = manager.load_spec(...)
except ValueError as e:
    logger.error(f"Failed to load: {e}")
    return {"status": "error", "message": str(e)}
```

### Resource Management
```python
# Context managers
async with client:
    ...

# Explicit cleanup
def shutdown():
    self.stop_file_watcher()
    self.openapi_manager.close()
```

### Async Best Practices
```python
# Task tracking per evitare GC
task = asyncio.create_task(...)
self._tasks.add(task)
task.add_done_callback(self._tasks.discard)
```

### Logging Strutturato
```python
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
```

## 📦 Dependency Management

### Core Dependencies
- **fastmcp**: Framework MCP
- **httpx**: HTTP client async
- **pyyaml**: Parsing OpenAPI YAML
- **watchdog**: File system monitoring
- **pydantic**: Data validation

### Dev Dependencies
- **ruff**: Linting & formatting
- **pytest**: Testing framework
- **mypy**: Type checking

### Gestione con uv
```toml
[project]
dependencies = [...]

[project.optional-dependencies]
dev = [...]
```

## 🚀 Performance Optimizations

### 1. Parser OpenAPI Sperimentale
```python
os.environ["FASTMCP_EXPERIMENTAL_ENABLE_NEW_OPENAPI_PARSER"] = "true"
```
- Performance migliorate
- Memoria ottimizzata
- Single-pass processing

### 2. Async HTTP Client
```python
client = httpx.AsyncClient(timeout=30.0)
```
- Non-blocking I/O
- Connection pooling
- Timeout configurabili

### 3. Caching Intelligente
```python
if name in self.specs and not force_reload:
    return self.specs[name]
```
- Evita ricaricamenti inutili
- Cache in-memory
- Invalidazione controllata

## 🧪 Testability

### Unit Testing
```python
@pytest.fixture
def manager() -> OpenAPIManager:
    return OpenAPIManager()

def test_load_spec(manager):
    spec = manager.load_spec("test", "path/to/spec.yaml")
    assert spec.name == "test"
```

### Integration Testing
```python
async with Client(server_config) as client:
    result = await client.call_tool("load_openapi_spec", ...)
    assert result["status"] == "success"
```

## 🔐 Security Considerations

### 1. URL Validation
- httpx gestisce SSL/TLS
- Timeout per evitare hanging
- Error handling per bad responses

### 2. File System Access
- Path validation con pathlib
- Monitoraggio limitato a directory specifica
- Nessuna esecuzione arbitraria

### 3. Input Validation
- Pydantic per validazione input
- Type hints per contract enforcement
- Error messages sicuri (no stack traces agli utenti)

## 📈 Scalability

### Horizontal Scaling
- Server stateless (tranne cache in-memory)
- Può essere containerizzato facilmente
- Load balancing compatible

### Vertical Scaling
- Async I/O per concorrenza
- Minimal memory footprint
- Efficiente gestione risorse

## 🔮 Future Enhancements

Possibili miglioramenti:

1. **Persistence Layer**
   - Database per specs
   - Redis per caching distribuito

2. **API Gateway Integration**
   - Auth/AuthZ layer
   - Rate limiting
   - Request/Response transformation

3. **Monitoring & Observability**
   - Metrics (Prometheus)
   - Tracing (OpenTelemetry)
   - Structured logging

4. **Advanced Features**
   - Schema evolution tracking
   - API versioning support
   - Webhook notifications

---

Questa architettura è progettata per essere:
- ✅ **Modulare**: Componenti ben separati
- ✅ **Estensibile**: Facile aggiungere features
- ✅ **Testabile**: Unit e integration tests
- ✅ **Performante**: Async I/O, caching
- ✅ **Type-safe**: Full type hints
- ✅ **Production-ready**: Error handling, logging
