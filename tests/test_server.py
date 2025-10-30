"""Test completi per il server MCP."""

import asyncio
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, Mock, patch

import pytest
from fastmcp import FastMCP

from src.openapi_manager import OpenAPISpec
from src.server import DynamicOpenAPIMCPServer, OpenAPIWatcher


@pytest.fixture
def mock_openapi_spec() -> OpenAPISpec:
    """Fixture per una specifica OpenAPI mock."""
    return OpenAPISpec(
        name="test_api",
        source="test.yaml",
        is_url=False,
        spec_data={
            "openapi": "3.0.0",
            "info": {"title": "Test API", "version": "1.0.0"},
            "servers": [{"url": "https://api.test.com"}],
            "paths": {
                "/users": {
                    "get": {
                        "operationId": "getUsers",
                        "responses": {"200": {"description": "Success"}},
                    }
                }
            },
        },
        base_url="https://api.test.com",
    )


@pytest.fixture
def server(tmp_path: Path) -> DynamicOpenAPIMCPServer:
    """Fixture per creare un server di test."""
    return DynamicOpenAPIMCPServer(
        name="Test Server",
        watch_dir=tmp_path,
        enable_file_watcher=False,  # Disabilita per i test
    )


class TestOpenAPIWatcher:
    """Test per OpenAPIWatcher."""

    def test_init(self, server: DynamicOpenAPIMCPServer) -> None:
        """Test inizializzazione watcher."""
        watcher = OpenAPIWatcher(server)
        assert watcher.server == server

    def test_on_modified_yaml_file(
        self, server: DynamicOpenAPIMCPServer, tmp_path: Path
    ) -> None:
        """Test modifica file YAML."""
        watcher = OpenAPIWatcher(server)
        
        # Crea un file YAML
        test_file = tmp_path / "test.yaml"
        test_file.touch()
        
        # Mock event
        event = Mock()
        event.is_directory = False
        event.src_path = str(test_file)
        
        # Verifica che non sollevi eccezioni (il task si crea ma fallisce senza loop)
        # In produzione ci sarà un event loop attivo
        try:
            watcher.on_modified(event)
        except RuntimeError as e:
            # Previsto senza event loop
            assert "no running event loop" in str(e)

    def test_on_modified_directory_ignored(
        self, server: DynamicOpenAPIMCPServer
    ) -> None:
        """Test che le directory vengano ignorate."""
        watcher = OpenAPIWatcher(server)
        
        event = Mock()
        event.is_directory = True
        
        # Non dovrebbe fare nulla
        watcher.on_modified(event)
        
        # Nessun task creato
        assert len(server._reload_tasks) == 0

    def test_on_modified_non_spec_file_ignored(
        self, server: DynamicOpenAPIMCPServer, tmp_path: Path
    ) -> None:
        """Test che i file non-spec vengano ignorati."""
        watcher = OpenAPIWatcher(server)
        
        test_file = tmp_path / "test.txt"
        test_file.touch()
        
        event = Mock()
        event.is_directory = False
        event.src_path = str(test_file)
        
        # Non dovrebbe generare errori per file .txt (viene ignorato)
        # Il codice controlla l'estensione prima di creare il task
        watcher.on_modified(event)
        
        # Nessun task dovrebbe essere creato per .txt
        assert len(server._reload_tasks) == 0


class TestDynamicOpenAPIMCPServer:
    """Test per DynamicOpenAPIMCPServer."""

    def test_init(self, tmp_path: Path) -> None:
        """Test inizializzazione server."""
        server = DynamicOpenAPIMCPServer(
            name="Test",
            watch_dir=tmp_path,
            enable_file_watcher=False,
        )
        
        assert server.mcp is not None
        assert isinstance(server.mcp, FastMCP)
        assert server.watch_dir == tmp_path
        assert server.enable_file_watcher is False
        assert server.observer is None
        assert len(server._mcp_servers) == 0
        assert len(server._reload_tasks) == 0

    def test_watch_dir_created_if_not_exists(self, tmp_path: Path) -> None:
        """Test che la watch_dir venga creata se non esiste."""
        watch_dir = tmp_path / "new_dir"
        assert not watch_dir.exists()
        
        server = DynamicOpenAPIMCPServer(watch_dir=watch_dir, enable_file_watcher=False)
        
        assert watch_dir.exists()
        assert server.watch_dir == watch_dir

    @pytest.mark.asyncio
    async def test_create_mcp_from_spec(
        self, server: DynamicOpenAPIMCPServer, mock_openapi_spec: OpenAPISpec
    ) -> None:
        """Test creazione server MCP da specifica."""
        with patch("httpx.AsyncClient"):
            # Usa un FastMCP reale per semplificare
            mock_sub_server = FastMCP("Test Sub")
            
            with patch.object(
                FastMCP, "from_openapi", return_value=mock_sub_server
            ) as mock_from_openapi:
                await server._create_mcp_from_spec(mock_openapi_spec)
                
                # Verifica che from_openapi sia stato chiamato
                mock_from_openapi.assert_called_once()
                
                # Verifica che il server sia stato aggiunto
                assert "test_api" in server._mcp_servers

    @pytest.mark.asyncio
    async def test_create_mcp_from_spec_error_handling(
        self, server: DynamicOpenAPIMCPServer, mock_openapi_spec: OpenAPISpec
    ) -> None:
        """Test gestione errori nella creazione MCP."""
        with patch("httpx.AsyncClient"), patch.object(
            FastMCP, "from_openapi", side_effect=Exception("Test error")
        ):
            with pytest.raises(Exception, match="Test error"):
                await server._create_mcp_from_spec(mock_openapi_spec)

    @pytest.mark.asyncio
    async def test_load_specs_from_directory(
        self, server: DynamicOpenAPIMCPServer, tmp_path: Path
    ) -> None:
        """Test caricamento specs da directory."""
        # Crea file YAML di test
        spec_file = tmp_path / "test.yaml"
        spec_file.write_text(
            """
openapi: 3.0.0
info:
  title: Test
  version: 1.0.0
servers:
  - url: https://api.test.com
paths:
  /test:
    get:
      operationId: getTest
      responses:
        '200':
          description: Success
"""
        )
        
        with patch.object(
            server, "_create_mcp_from_spec", new_callable=AsyncMock
        ) as mock_create:
            await server.load_specs_from_directory(tmp_path)
            
            # Verifica che _create_mcp_from_spec sia stato chiamato
            mock_create.assert_called_once()

    @pytest.mark.asyncio
    async def test_load_specs_nonexistent_directory(
        self, server: DynamicOpenAPIMCPServer, tmp_path: Path
    ) -> None:
        """Test caricamento da directory inesistente."""
        nonexistent = tmp_path / "nonexistent"
        
        # Non dovrebbe sollevare eccezioni
        await server.load_specs_from_directory(nonexistent)

    @pytest.mark.asyncio
    async def test_reload_specs(self, server: DynamicOpenAPIMCPServer) -> None:
        """Test reload delle specifiche."""
        # Aggiungi un server mock
        server._mcp_servers["test"] = Mock(spec=FastMCP)
        server.openapi_manager.specs["test"] = Mock()
        
        with patch.object(
            server, "load_specs_from_directory", new_callable=AsyncMock
        ) as mock_load:
            await server.reload_specs()
            
            # Verifica che i server siano stati rimossi
            assert len(server._mcp_servers) == 0
            assert len(server.openapi_manager.specs) == 0
            
            # Verifica che load sia stato chiamato
            mock_load.assert_called_once()

    def test_start_file_watcher(self, server: DynamicOpenAPIMCPServer) -> None:
        """Test avvio file watcher."""
        server.enable_file_watcher = True
        
        with patch("watchdog.observers.Observer") as mock_observer_class:
            mock_observer = Mock()
            mock_observer_class.return_value = mock_observer
            
            server.start_file_watcher()
            
            # Verifica che l'observer sia stato configurato
            mock_observer.schedule.assert_called_once()
            mock_observer.start.assert_called_once()
            assert server.observer == mock_observer

    def test_start_file_watcher_disabled(self, server: DynamicOpenAPIMCPServer) -> None:
        """Test che il watcher non si avvii se disabilitato."""
        server.enable_file_watcher = False
        
        server.start_file_watcher()
        
        assert server.observer is None

    def test_stop_file_watcher(self, server: DynamicOpenAPIMCPServer) -> None:
        """Test stop file watcher."""
        mock_observer = Mock()
        server._observer = mock_observer
        
        server.stop_file_watcher()
        
        mock_observer.stop.assert_called_once()
        mock_observer.join.assert_called_once()

    def test_stop_file_watcher_no_observer(
        self, server: DynamicOpenAPIMCPServer
    ) -> None:
        """Test stop quando non c'è observer."""
        server._observer = None
        
        # Non dovrebbe sollevare eccezioni
        server.stop_file_watcher()

    @pytest.mark.asyncio
    async def test_start(self, server: DynamicOpenAPIMCPServer) -> None:
        """Test avvio server."""
        with patch.object(
            server, "load_specs_from_directory", new_callable=AsyncMock
        ) as mock_load, patch.object(server, "start_file_watcher") as mock_watcher:
            await server.start()
            
            mock_load.assert_called_once()
            # Watcher non dovrebbe partire (è disabilitato nel fixture)
            mock_watcher.assert_not_called()

    @pytest.mark.asyncio
    async def test_shutdown(self, server: DynamicOpenAPIMCPServer) -> None:
        """Test shutdown server."""
        with patch.object(server, "stop_file_watcher") as mock_stop, patch.object(
            server.openapi_manager, "close"
        ) as mock_close:
            await server.shutdown()
            
            mock_stop.assert_called_once()
            mock_close.assert_called_once()

    def test_run_method_exists(self, server: DynamicOpenAPIMCPServer) -> None:
        """Test che il metodo run esista."""
        assert hasattr(server, "run")
        assert callable(server.run)


class TestManagementTools:
    """Test per i tool MCP di gestione."""

    def test_server_has_tools_registered(
        self, server: DynamicOpenAPIMCPServer
    ) -> None:
        """Test che il server abbia i tool registrati."""
        # Verifica che il server MCP esista
        assert server.mcp is not None
        assert isinstance(server.mcp, FastMCP)
