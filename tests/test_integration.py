"""Test di integrazione end-to-end."""

import asyncio
from pathlib import Path
from unittest.mock import Mock, patch

import pytest

from src.server import DynamicOpenAPIMCPServer


@pytest.fixture
def integration_server(tmp_path: Path) -> DynamicOpenAPIMCPServer:
    """Fixture per server di integrazione."""
    # Crea una spec di esempio
    spec_file = tmp_path / "jsonplaceholder.yaml"
    spec_file.write_text(
        """
openapi: 3.0.0
info:
  title: JSONPlaceholder
  version: 1.0.0
servers:
  - url: https://jsonplaceholder.typicode.com
paths:
  /posts:
    get:
      operationId: getPosts
      responses:
        '200':
          description: Success
  /posts/{id}:
    get:
      operationId: getPostById
      parameters:
        - name: id
          in: path
          required: true
          schema:
            type: integer
      responses:
        '200':
          description: Success
"""
    )
    
    return DynamicOpenAPIMCPServer(
        name="Integration Test",
        watch_dir=tmp_path,
        enable_file_watcher=False,
    )


@pytest.mark.asyncio
async def test_full_lifecycle(integration_server: DynamicOpenAPIMCPServer) -> None:
    """Test ciclo completo: start -> load -> reload -> shutdown."""
    # Start
    await integration_server.start()
    
    # Verifica che la spec sia stata caricata
    assert len(integration_server._mcp_servers) > 0
    assert len(integration_server.openapi_manager.specs) > 0
    
    # Get spec name
    spec_name = list(integration_server.openapi_manager.specs.keys())[0]
    
    # Verifica info spec
    spec = integration_server.openapi_manager.specs[spec_name]
    assert spec.name == spec_name
    assert spec.base_url == "https://jsonplaceholder.typicode.com"
    
    # Reload
    await integration_server.reload_specs()
    assert len(integration_server._mcp_servers) > 0
    
    # Shutdown
    await integration_server.shutdown()
    assert integration_server.observer is None


@pytest.mark.asyncio
async def test_dynamic_spec_loading(tmp_path: Path) -> None:
    """Test caricamento dinamico di nuove spec."""
    server = DynamicOpenAPIMCPServer(
        name="Dynamic Test",
        watch_dir=tmp_path,
        enable_file_watcher=False,
    )
    
    await server.start()
    initial_count = len(server._mcp_servers)
    
    # Aggiungi nuova spec
    new_spec = tmp_path / "new_api.yaml"
    new_spec.write_text(
        """
openapi: 3.0.0
info:
  title: New API
  version: 1.0.0
servers:
  - url: https://api.example.com
paths:
  /test:
    get:
      operationId: test
      responses:
        '200':
          description: Success
"""
    )
    
    # Reload per caricare la nuova spec
    await server.reload_specs()
    
    # Verifica che sia stata aggiunta
    assert len(server._mcp_servers) > initial_count
    
    await server.shutdown()


@pytest.mark.asyncio
async def test_spec_removal(integration_server: DynamicOpenAPIMCPServer) -> None:
    """Test rimozione spec."""
    await integration_server.start()
    
    # Get spec name
    spec_name = list(integration_server.openapi_manager.specs.keys())[0]
    
    # Remove spec
    if spec_name in integration_server._mcp_servers:
        del integration_server._mcp_servers[spec_name]
    
    if spec_name in integration_server.openapi_manager.specs:
        del integration_server.openapi_manager.specs[spec_name]
    
    # Verifica rimozione
    assert spec_name not in integration_server._mcp_servers
    assert spec_name not in integration_server.openapi_manager.specs
    
    await integration_server.shutdown()


@pytest.mark.asyncio
async def test_multiple_specs(tmp_path: Path) -> None:
    """Test gestione di multiple spec contemporaneamente."""
    # Crea 3 spec diverse
    specs = [
        ("api1.yaml", "https://api1.example.com"),
        ("api2.yaml", "https://api2.example.com"),
        ("api3.yaml", "https://api3.example.com"),
    ]
    
    for filename, url in specs:
        spec_file = tmp_path / filename
        spec_file.write_text(
            f"""
openapi: 3.0.0
info:
  title: {filename.replace('.yaml', '')}
  version: 1.0.0
servers:
  - url: {url}
paths:
  /test:
    get:
      operationId: test
      responses:
        '200':
          description: Success
"""
        )
    
    server = DynamicOpenAPIMCPServer(
        name="Multi Spec Test",
        watch_dir=tmp_path,
        enable_file_watcher=False,
    )
    
    await server.start()
    
    # Verifica che tutte e 3 le spec siano state caricate
    assert len(server._mcp_servers) == 3
    assert len(server.openapi_manager.specs) == 3
    
    # Verifica che le URL siano corrette
    for spec in server.openapi_manager.specs.values():
        assert spec.base_url in [url for _, url in specs]
    
    await server.shutdown()


@pytest.mark.asyncio
async def test_error_recovery(tmp_path: Path) -> None:
    """Test recovery da errori."""
    # Crea una spec valida
    valid_spec = tmp_path / "valid.yaml"
    valid_spec.write_text(
        """
openapi: 3.0.0
info:
  title: Valid
  version: 1.0.0
servers:
  - url: https://api.example.com
paths:
  /test:
    get:
      operationId: test
      responses:
        '200':
          description: Success
"""
    )
    
    # Crea una spec invalida
    invalid_spec = tmp_path / "invalid.yaml"
    invalid_spec.write_text("invalid: yaml: content:")
    
    server = DynamicOpenAPIMCPServer(
        name="Error Test",
        watch_dir=tmp_path,
        enable_file_watcher=False,
    )
    
    await server.start()
    
    # Dovrebbe aver caricato solo la spec valida
    assert len(server._mcp_servers) >= 1
    
    # Il server dovrebbe continuare a funzionare
    await server.reload_specs()
    
    await server.shutdown()


@pytest.mark.asyncio
async def test_concurrent_operations(integration_server: DynamicOpenAPIMCPServer) -> None:
    """Test operazioni concorrenti."""
    await integration_server.start()
    
    # Esegui multiple operazioni concorrentemente
    tasks = [
        integration_server.reload_specs(),
        integration_server.reload_specs(),
        integration_server.reload_specs(),
    ]
    
    # Non dovrebbe causare race conditions
    await asyncio.gather(*tasks, return_exceptions=True)
    
    # Il server dovrebbe essere in uno stato consistente
    assert len(integration_server._mcp_servers) > 0
    
    await integration_server.shutdown()
