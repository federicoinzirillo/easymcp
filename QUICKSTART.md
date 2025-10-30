# Guida Rapida - Dynamic MCP OpenAPI Server

## 🚀 Quick Start (3 passi)

### 1. Installa dipendenze
```bash
uv sync --dev
```

### 2. Aggiungi una specifica OpenAPI
Crea un file YAML in `openapi_specs/`:
```bash
cp my-api.yaml openapi_specs/
```

### 3. Avvia il server
```bash
python -m src.main
```

Il server è attivo! 🎉

## 📝 Esempi Pratici

### Esempio 1: API Pubblica (JSONPlaceholder)

Il progetto include già un esempio funzionante. Prova così:

```bash
# Avvia il server
python -m src.main

# In un altro terminale, usa un client MCP per testare
python examples/test_client.py
```

### Esempio 2: Aggiungere un'API Custom

Crea `openapi_specs/my-api.yaml`:

```yaml
openapi: 3.0.0
info:
  title: My API
  version: 1.0.0
servers:
  - url: https://api.example.com
paths:
  /users:
    get:
      summary: Get users
      operationId: getUsers
      responses:
        '200':
          description: Success
```

Il server rileverà automaticamente il nuovo file e caricherà l'API! 🔄

### Esempio 3: Caricare API da URL

Usa il tool MCP `load_openapi_spec`:

```python
# Da un client MCP
await client.call_tool(
    "load_openapi_spec",
    arguments={
        "name": "github",
        "source": "https://raw.githubusercontent.com/github/rest-api-description/main/descriptions/api.github.com/api.github.com.yaml"
    }
)
```

## 🛠️ Tool MCP Disponibili

### Gestione Specifiche

1. **`load_openapi_spec`** - Carica nuova specifica
   ```python
   {
       "name": "petstore",
       "source": "https://petstore3.swagger.io/api/v3/openapi.json"
   }
   ```

2. **`list_openapi_specs`** - Elenca specifiche caricate
   ```python
   {}  # Nessun parametro
   ```

3. **`get_openapi_spec_info`** - Info su una specifica
   ```python
   {"name": "petstore"}
   ```

4. **`remove_openapi_spec`** - Rimuovi specifica
   ```python
   {"name": "petstore"}
   ```

5. **`reload_all_specs`** - Ricarica tutte le specifiche
   ```python
   {}  # Nessun parametro
   ```

### Tool Generati dall'API

Per ogni endpoint OpenAPI, viene creato un tool MCP.

Esempio con JSONPlaceholder:
- `example_getPosts` - GET /posts
- `example_createPost` - POST /posts
- `example_getPostById` - GET /posts/{id}
- `example_updatePost` - PUT /posts/{id}
- `example_deletePost` - DELETE /posts/{id}

## 🔧 Comandi di Sviluppo

```bash
# Avvia server
python dev.py server

# Esegui test
python dev.py test

# Lint codice
python dev.py lint

# Formatta codice
python dev.py format

# Type checking
python dev.py typecheck

# Installa dipendenze
python dev.py install
```

## 📦 Installazione in Client MCP

### Claude Desktop
```bash
./install_claude.sh
```

### Cursor
```bash
./install_cursor.sh
```

### Manuale
```bash
fastmcp install claude-desktop src/main.py \
  --name "Dynamic OpenAPI MCP" \
  --with httpx pyyaml watchdog pydantic "fastmcp>=2.11.0"
```

## 🎯 Use Cases

### 1. Testing API Development
Sviluppi un'API? Usa questo server per testarla istantaneamente con un LLM:

```bash
# 1. Esporta la tua spec OpenAPI
# 2. Copiala in openapi_specs/
# 3. Il server la carica automaticamente
# 4. Chatta con Claude usando la tua API!
```

### 2. Multiple API Integration
Lavori con più API? Caricale tutte:

```bash
openapi_specs/
├── stripe.yaml
├── github.yaml
├── slack.yaml
└── custom-api.yaml
```

Tutte disponibili simultaneamente nel tuo client MCP!

### 3. Dynamic API Updates
L'API cambia durante lo sviluppo? Nessun problema:

1. Modifica il file YAML
2. Il server rileva il cambio automaticamente
3. Ricarica la specifica
4. Continua a lavorare senza restart!

## 🚨 Troubleshooting

### Il server non si avvia?
```bash
# Verifica che le dipendenze siano installate
uv sync --dev

# Controlla che Python sia 3.11+
python --version
```

### OpenAPI spec non carica?
```bash
# Verifica la validità della spec
# Usa: https://editor.swagger.io/

# Controlla i log del server per errori specifici
```

### Hot reload non funziona?
```bash
# Assicurati che il file sia in openapi_specs/
# e abbia estensione .yaml, .yml, o .json
ls -la openapi_specs/
```

## 📚 Risorse Utili

- [FastMCP Docs](https://gofastmcp.com)
- [OpenAPI Spec](https://spec.openapis.org/oas/latest.html)
- [Swagger Editor](https://editor.swagger.io/)
- [Public APIs](https://github.com/public-apis/public-apis)

## 💡 Tips & Tricks

### Tip 1: Parser Ottimizzato
Il nuovo parser OpenAPI sperimentale è già abilitato per migliori performance:
```python
os.environ["FASTMCP_EXPERIMENTAL_ENABLE_NEW_OPENAPI_PARSER"] = "true"
```

### Tip 2: Base URL Override
Se il server OpenAPI non funziona, specifica un base_url custom:
```python
load_openapi_spec(
    name="api",
    source="spec.yaml",
    base_url="https://api-production.example.com"  # Override!
)
```

### Tip 3: Monitoring delle Modifiche
Il server monitora automaticamente `openapi_specs/` per cambiamenti.
Disabilita se non necessario:
```python
server = DynamicOpenAPIMCPServer(
    enable_file_watcher=False  # Disabilita hot reload
)
```

---

Hai domande? Apri un issue! 🎉
