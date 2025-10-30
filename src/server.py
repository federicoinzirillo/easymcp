"""MCP Server con supporto per OpenAPI dinamico."""

import asyncio
import logging
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal

import httpx
from fastmcp import FastMCP
from watchdog.events import FileSystemEvent, FileSystemEventHandler

from src.openapi_manager import OpenAPIManager, OpenAPISpec

if TYPE_CHECKING:
    from watchdog.observers import Observer

# Import metriche (opzionale)
try:
    from src import metrics  # type: ignore[import-not-found]

    METRICS_ENABLED = True
except ImportError:
    METRICS_ENABLED = False
    metrics = None  # type: ignore[assignment]

# Configurazione logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


class OpenAPIWatcher(FileSystemEventHandler):
    """Watcher per rilevare modifiche ai file OpenAPI."""

    def __init__(self, server: "DynamicOpenAPIMCPServer") -> None:
        """Inizializza il watcher.

        Args:
            server: Server MCP da aggiornare quando cambiano le specifiche
        """
        self.server = server
        super().__init__()

    def on_modified(self, event: FileSystemEvent) -> None:
        """Gestisce la modifica di un file.

        Args:
            event: Evento del file system
        """
        if event.is_directory:
            return

        # Se non è un file o non è YAML/JSON, ignora
        path = Path(str(event.src_path))
        if path.suffix.lower() not in [".yaml", ".yml", ".json"]:
            return

        logger.info(f"Detected change in OpenAPI spec: {path}")
        # Schedula il reload in modo async-safe
        task = asyncio.create_task(self.server.reload_specs())
        # Store reference to prevent garbage collection
        self.server._reload_tasks.add(task)
        task.add_done_callback(self.server._reload_tasks.discard)


class DynamicOpenAPIMCPServer:
    """Server MCP che supporta OpenAPI dinamico con hot reload."""

    def __init__(
        self,
        name: str = "Dynamic OpenAPI MCP Server",
        watch_dir: Path | None = None,
        enable_file_watcher: bool = True,
    ) -> None:
        """Inizializza il server MCP.

        Args:
            name: Nome del server MCP
            watch_dir: Directory da monitorare per modifiche OpenAPI
            enable_file_watcher: Abilita il monitoraggio automatico dei file
        """
        self.mcp = FastMCP(name)
        self.openapi_manager = OpenAPIManager()
        self.watch_dir = watch_dir or Path.cwd() / "openapi_specs"
        self.watch_dir.mkdir(exist_ok=True)
        self.enable_file_watcher = enable_file_watcher
        self._observer: object | None = None
        self._mcp_servers: dict[str, FastMCP] = {}
        self._reload_tasks: set[asyncio.Task[None]] = set()
    
    @property
    def observer(self) -> object | None:
        """Property per compatibilità."""
        return self._observer

        # Registra i tool MCP di base
        self._register_management_tools()

        logger.info(f"Initialized {name}")

    def _register_management_tools(self) -> None:
        """Registra i tool per la gestione dinamica delle specifiche OpenAPI."""

        @self.mcp.tool()
        async def load_openapi_spec(
            name: str, source: str, base_url: str | None = None
        ) -> dict[str, Any]:
            """Carica una nuova specifica OpenAPI e la rende disponibile come MCP tools.

            Args:
                name: Nome identificativo della specifica
                source: URL o path al file della specifica OpenAPI
                base_url: URL base per le chiamate API (opzionale)

            Returns:
                Informazioni sulla specifica caricata
            """
            try:
                spec = self.openapi_manager.load_spec(name, source, base_url, force_reload=True)
                await self._create_mcp_from_spec(spec)
                return {
                    "status": "success",
                    "name": spec.name,
                    "source": spec.source,
                    "base_url": spec.base_url,
                    "endpoints": len(spec.spec_data.get("paths", {})),
                }
            except Exception as e:
                logger.error(f"Failed to load OpenAPI spec: {e}")
                return {"status": "error", "message": str(e)}

        @self.mcp.tool()
        def list_openapi_specs() -> dict[str, list[str]]:
            """Elenca tutte le specifiche OpenAPI caricate.

            Returns:
                Lista dei nomi delle specifiche caricate
            """
            specs = self.openapi_manager.list_specs()
            return {"specs": specs}

        @self.mcp.tool()
        def get_openapi_spec_info(name: str) -> dict[str, Any]:
            """Ottiene informazioni dettagliate su una specifica OpenAPI.

            Args:
                name: Nome della specifica

            Returns:
                Informazioni sulla specifica
            """
            spec = self.openapi_manager.get_spec(name)
            if not spec:
                return {"status": "error", "message": f"Spec '{name}' not found"}

            return {
                "status": "success",
                "name": spec.name,
                "source": spec.source,
                "is_url": spec.is_url,
                "base_url": spec.base_url,
                "endpoints": len(spec.spec_data.get("paths", {})),
                "version": spec.spec_data.get("info", {}).get("version"),
                "title": spec.spec_data.get("info", {}).get("title"),
            }

        @self.mcp.tool()
        async def remove_openapi_spec(name: str) -> dict[str, Any]:
            """Rimuove una specifica OpenAPI caricata.

            Args:
                name: Nome della specifica da rimuovere

            Returns:
                Risultato dell'operazione
            """
            if self.openapi_manager.remove_spec(name):
                if name in self._mcp_servers:
                    del self._mcp_servers[name]
                return {"status": "success", "message": f"Removed spec '{name}'"}
            return {"status": "error", "message": f"Spec '{name}' not found"}

        @self.mcp.tool()
        async def reload_all_specs() -> dict[str, Any]:
            """Ricarica tutte le specifiche OpenAPI.

            Returns:
                Risultato dell'operazione
            """
            await self.reload_specs()
            return {"status": "success", "message": "All specs reloaded"}

    async def _create_mcp_from_spec(self, spec: OpenAPISpec) -> None:
        """Crea un server MCP da una specifica OpenAPI.

        Args:
            spec: Specifica OpenAPI da convertire
        """
        try:
            # Crea un client HTTP per le chiamate API
            base_url = spec.base_url if spec.base_url else ""
            client = httpx.AsyncClient(base_url=base_url, timeout=30.0)

            # Crea un server MCP dalla specifica OpenAPI
            # Usa il nuovo parser sperimentale per migliori performance
            openapi_mcp = FastMCP.from_openapi(
                openapi_spec=spec.spec_data,
                client=client,
                name=f"{spec.name} API",
            )

            # Aggiungi il server come composizione nel server principale
            # Usa import_server per copiare i componenti con prefisso
            await self.mcp.import_server(openapi_mcp, prefix=spec.name)
            self._mcp_servers[spec.name] = openapi_mcp

            logger.info(
                f"Created MCP server for OpenAPI spec '{spec.name}' "
                f"with {len(spec.spec_data.get('paths', {}))} endpoints"
            )

        except Exception as e:
            logger.error(f"Failed to create MCP server from spec '{spec.name}': {e}")
            raise

    async def load_specs_from_directory(self, directory: Path | None = None) -> None:
        """Carica tutte le specifiche OpenAPI da una directory.

        Args:
            directory: Directory contenente le specifiche (default: self.watch_dir)
        """
        directory = directory or self.watch_dir
        if not directory.exists():
            logger.warning(f"OpenAPI specs directory not found: {directory}")
            return

        logger.info(f"Loading OpenAPI specs from: {directory}")

        for spec_file in directory.glob("*.yaml"):
            try:
                name = spec_file.stem
                spec = self.openapi_manager.load_spec(name, str(spec_file))
                await self._create_mcp_from_spec(spec)
                logger.info(f"Loaded OpenAPI spec: {name}")
            except Exception as e:
                logger.error(f"Failed to load spec from {spec_file}: {e}")

        for spec_file in directory.glob("*.json"):
            try:
                name = spec_file.stem
                spec = self.openapi_manager.load_spec(name, str(spec_file))
                await self._create_mcp_from_spec(spec)
                logger.info(f"Loaded OpenAPI spec: {name}")
            except Exception as e:
                logger.error(f"Failed to load spec from {spec_file}: {e}")

    async def reload_specs(self) -> None:
        """Ricarica tutte le specifiche OpenAPI dalla directory."""
        logger.info("Reloading all OpenAPI specs...")

                    # Metriche
            if METRICS_ENABLED and metrics:
                duration = time.time() - start_time
                metrics.spec_load_duration_seconds.labels(spec_name=spec.name).observe(
                    duration
                )
                metrics.specs_loaded_total.labels(spec_name=spec.name).inc()

    def start_file_watcher(self) -> None:
        """Avvia il file watcher per il hot reload."""
        if not self.enable_file_watcher:
            return

        from watchdog.observers import Observer

        observer = Observer()
        event_handler = OpenAPIWatcher(self)
        observer.schedule(event_handler, str(self.watch_dir), recursive=False)
        observer.start()
        self._observer = observer
        logger.info(f"Started file watcher on: {self.watch_dir}")

    def stop_file_watcher(self) -> None:
        """Ferma il file watcher."""
        if self._observer and hasattr(self._observer, "stop"):
            self._observer.stop()  # type: ignore[attr-defined]
            self._observer.join()  # type: ignore[attr-defined]
            logger.info("Stopped file watcher")

    async def start(self) -> None:
        """Avvia il server e carica le specifiche."""
        logger.info("Starting MCP Server...")

        # Carica le specifiche dalla directory
        await self.load_specs_from_directory(self.watch_dir)

                        # Aggiorna metriche
        if METRICS_ENABLED and metrics:
            metrics.active_specs.set(len(self._mcp_servers))

        # Start file watcher if enabled
        if self.enable_file_watcher:
            self.start_file_watcher()

        logger.info("MCP Server started successfully")

    async def shutdown(self) -> None:
        """Shutdown del server."""
        self.stop_file_watcher()
        self.openapi_manager.close()
        logger.info("MCP Server shutdown complete")

    def run(
        self,
        transport: Literal["stdio", "http", "sse", "streamable-http"] = "stdio",
    ) -> None:
        """Esegue il server MCP.

        Args:
            transport: Tipo di trasporto ('stdio', 'sse', o 'streamable-http')
        """
        # Setup iniziale
        asyncio.run(self.start())

        try:
            # Esegui il server con il trasporto specificato
            self.mcp.run(transport=transport)
        finally:
            # Cleanup
            asyncio.run(self.shutdown())
