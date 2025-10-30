"""MCP Server con supporto per OpenAPI dinamico.""""""MCP Server con supporto per OpenAPI dinamico."""



import asyncioimport asyncio

import loggingimport logging

import timefrom pathlib import Path

from pathlib import Pathfrom typing import TYPE_CHECKING, Any, Literal

from typing import TYPE_CHECKING, Any, Literal

import httpx

import httpxfrom fastmcp import FastMCP

from fastmcp import FastMCPfrom watchdog.events import FileSystemEvent, FileSystemEventHandler

from watchdog.events import FileSystemEvent, FileSystemEventHandler

from src.openapi_manager import OpenAPIManager, OpenAPISpec

from src.openapi_manager import OpenAPIManager, OpenAPISpec

if TYPE_CHECKING:

if TYPE_CHECKING:    from watchdog.observers import Observer

    from watchdog.observers import Observer

# Import metriche (opzionale)

# Import metriche (opzionale)try:

try:    from src import metrics  # type: ignore[import-not-found]

    from src import metrics

    METRICS_ENABLED = True

    METRICS_ENABLED = Trueexcept ImportError:

except ImportError:    METRICS_ENABLED = False

    METRICS_ENABLED = False    metrics = None  # type: ignore[assignment]

    metrics = None  # type: ignore[assignment]

# Configurazione logging

# Configurazione logginglogging.basicConfig(

logging.basicConfig(    level=logging.INFO,

    level=logging.INFO,    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",

    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",)

)logger = logging.getLogger(__name__)

logger = logging.getLogger(__name__)



class OpenAPIWatcher(FileSystemEventHandler):

class OpenAPIWatcher(FileSystemEventHandler):    """Watcher per rilevare modifiche ai file OpenAPI."""

    """Watcher per rilevare modifiche ai file OpenAPI."""

    def __init__(self, server: "DynamicOpenAPIMCPServer") -> None:

    def __init__(self, server: "DynamicOpenAPIMCPServer") -> None:        """Inizializza il watcher.

        """Inizializza il watcher.

        Args:

        Args:            server: Server MCP da aggiornare quando cambiano le specifiche

            server: Server MCP da aggiornare quando cambiano le specifiche        """

        """        self.server = server

        self.server = server        super().__init__()

        super().__init__()

    def on_modified(self, event: FileSystemEvent) -> None:

    def on_modified(self, event: FileSystemEvent) -> None:        """Gestisce la modifica di un file.

        """Gestisce la modifica di un file.

        Args:

        Args:            event: Evento del file system

            event: Evento del file system        """

        """        if event.is_directory:

        if event.is_directory:            return

            return

        # Se non è un file o non è YAML/JSON, ignora

        # Se non è un file o non è YAML/JSON, ignora        path = Path(str(event.src_path))

        path = Path(str(event.src_path))        if path.suffix.lower() not in [".yaml", ".yml", ".json"]:

        if path.suffix.lower() not in [".yaml", ".yml", ".json"]:            return

            return

        logger.info(f"Detected change in OpenAPI spec: {path}")

        logger.info(f"Detected change in OpenAPI spec: {path}")        # Schedula il reload in modo async-safe

        # Schedula il reload in modo async-safe        task = asyncio.create_task(self.server.reload_specs())

        task = asyncio.create_task(self.server.reload_specs())        # Store reference to prevent garbage collection

        # Store reference to prevent garbage collection        self.server._reload_tasks.add(task)

        self.server._reload_tasks.add(task)        task.add_done_callback(self.server._reload_tasks.discard)

        task.add_done_callback(self.server._reload_tasks.discard)



class DynamicOpenAPIMCPServer:

class DynamicOpenAPIMCPServer:    """Server MCP che supporta OpenAPI dinamico con hot reload."""

    """Server MCP che supporta OpenAPI dinamico con hot reload."""

    def __init__(

    def __init__(        self,

        self,        name: str = "Dynamic OpenAPI MCP Server",

        name: str = "Dynamic OpenAPI MCP Server",        watch_dir: Path | None = None,

        watch_dir: Path | None = None,        enable_file_watcher: bool = True,

        enable_file_watcher: bool = True,    ) -> None:

    ) -> None:        """Inizializza il server MCP.

        """Inizializza il server MCP.

        Args:

        Args:            name: Nome del server MCP

            name: Nome del server MCP            watch_dir: Directory da monitorare per modifiche OpenAPI

            watch_dir: Directory da monitorare per modifiche OpenAPI            enable_file_watcher: Abilita il monitoraggio automatico dei file

            enable_file_watcher: Abilita il monitoraggio automatico dei file        """

        """        self.mcp = FastMCP(name)

        self.mcp = FastMCP(name)        self.openapi_manager = OpenAPIManager()

        self.openapi_manager = OpenAPIManager()        self.watch_dir = watch_dir or Path.cwd() / "openapi_specs"

        self.watch_dir = watch_dir or Path.cwd() / "openapi_specs"        self.watch_dir.mkdir(exist_ok=True)

        self.watch_dir.mkdir(exist_ok=True)        self.enable_file_watcher = enable_file_watcher

        self.enable_file_watcher = enable_file_watcher        self._observer: object | None = None

        self._observer: object | None = None        self._mcp_servers: dict[str, FastMCP] = {}

        self._mcp_servers: dict[str, FastMCP] = {}        self._reload_tasks: set[asyncio.Task[None]] = set()

        self._reload_tasks: set[asyncio.Task[None]] = set()    

    @property

        # Registra i tool MCP di base    def observer(self) -> object | None:

        self._register_management_tools()        """Property per compatibilità."""

        return self._observer

        logger.info(f"Initialized {name}")

        # Registra i tool MCP di base

    @property        self._register_management_tools()

    def observer(self) -> object | None:

        """Property per compatibilità con i test."""        logger.info(f"Initialized {name}")

        return self._observer

    def _register_management_tools(self) -> None:

    def _register_management_tools(self) -> None:        """Registra i tool per la gestione dinamica delle specifiche OpenAPI."""

        """Registra i tool per la gestione dinamica delle specifiche OpenAPI."""

        @self.mcp.tool()

        @self.mcp.tool()        async def load_openapi_spec(

        async def load_openapi_spec(            name: str, source: str, base_url: str | None = None

            name: str, source: str, base_url: str | None = None        ) -> dict[str, Any]:

        ) -> dict[str, Any]:            """Carica una nuova specifica OpenAPI e la rende disponibile come MCP tools.

            """Carica una nuova specifica OpenAPI e la rende disponibile come MCP tools.

            Args:

            Args:                name: Nome identificativo della specifica

                name: Nome identificativo della specifica                source: URL o path al file della specifica OpenAPI

                source: URL o path al file della specifica OpenAPI                base_url: URL base per le chiamate API (opzionale)

                base_url: URL base per le chiamate API (opzionale)

            Returns:

            Returns:                Informazioni sulla specifica caricata

                Informazioni sulla specifica caricata            """

            """            try:

            try:                spec = self.openapi_manager.load_spec(name, source, base_url, force_reload=True)

                spec = self.openapi_manager.load_spec(                await self._create_mcp_from_spec(spec)

                    name, source, base_url, force_reload=True                return {

                )                    "status": "success",

                await self._create_mcp_from_spec(spec)                    "name": spec.name,

                return {                    "source": spec.source,

                    "status": "success",                    "base_url": spec.base_url,

                    "name": spec.name,                    "endpoints": len(spec.spec_data.get("paths", {})),

                    "source": spec.source,                }

                    "base_url": spec.base_url,            except Exception as e:

                    "endpoints": len(spec.spec_data.get("paths", {})),                logger.error(f"Failed to load OpenAPI spec: {e}")

                }                return {"status": "error", "message": str(e)}

            except Exception as e:

                logger.error(f"Failed to load OpenAPI spec: {e}")        @self.mcp.tool()

                return {"status": "error", "message": str(e)}        def list_openapi_specs() -> dict[str, list[str]]:

            """Elenca tutte le specifiche OpenAPI caricate.

        @self.mcp.tool()

        def list_openapi_specs() -> dict[str, list[str]]:            Returns:

            """Elenca tutte le specifiche OpenAPI caricate.                Lista dei nomi delle specifiche caricate

            """

            Returns:            specs = self.openapi_manager.list_specs()

                Lista dei nomi delle specifiche caricate            return {"specs": specs}

            """

            specs = self.openapi_manager.list_specs()        @self.mcp.tool()

            return {"specs": specs}        def get_openapi_spec_info(name: str) -> dict[str, Any]:

            """Ottiene informazioni dettagliate su una specifica OpenAPI.

        @self.mcp.tool()

        def get_openapi_spec_info(name: str) -> dict[str, Any]:            Args:

            """Ottiene informazioni dettagliate su una specifica OpenAPI.                name: Nome della specifica



            Args:            Returns:

                name: Nome della specifica                Informazioni sulla specifica

            """

            Returns:            spec = self.openapi_manager.get_spec(name)

                Informazioni sulla specifica            if not spec:

            """                return {"status": "error", "message": f"Spec '{name}' not found"}

            spec = self.openapi_manager.get_spec(name)

            if not spec:            return {

                return {"status": "error", "message": f"Spec '{name}' not found"}                "status": "success",

                "name": spec.name,

            return {                "source": spec.source,

                "status": "success",                "is_url": spec.is_url,

                "name": spec.name,                "base_url": spec.base_url,

                "source": spec.source,                "endpoints": len(spec.spec_data.get("paths", {})),

                "is_url": spec.is_url,                "version": spec.spec_data.get("info", {}).get("version"),

                "base_url": spec.base_url,                "title": spec.spec_data.get("info", {}).get("title"),

                "endpoints": len(spec.spec_data.get("paths", {})),            }

                "version": spec.spec_data.get("info", {}).get("version"),

                "title": spec.spec_data.get("info", {}).get("title"),        @self.mcp.tool()

            }        async def remove_openapi_spec(name: str) -> dict[str, Any]:

            """Rimuove una specifica OpenAPI caricata.

        @self.mcp.tool()

        async def remove_openapi_spec(name: str) -> dict[str, Any]:            Args:

            """Rimuove una specifica OpenAPI caricata.                name: Nome della specifica da rimuovere



            Args:            Returns:

                name: Nome della specifica da rimuovere                Risultato dell'operazione

            """

            Returns:            if self.openapi_manager.remove_spec(name):

                Risultato dell'operazione                if name in self._mcp_servers:

            """                    del self._mcp_servers[name]

            if self.openapi_manager.remove_spec(name):                return {"status": "success", "message": f"Removed spec '{name}'"}

                if name in self._mcp_servers:            return {"status": "error", "message": f"Spec '{name}' not found"}

                    del self._mcp_servers[name]

                        @self.mcp.tool()

                # Aggiorna metriche        async def reload_all_specs() -> dict[str, Any]:

                if METRICS_ENABLED and metrics:            """Ricarica tutte le specifiche OpenAPI.

                    metrics.active_specs.set(len(self._mcp_servers))

                            Returns:

                return {"status": "success", "message": f"Removed spec '{name}'"}                Risultato dell'operazione

            return {"status": "error", "message": f"Spec '{name}' not found"}            """

            await self.reload_specs()

        @self.mcp.tool()            return {"status": "success", "message": "All specs reloaded"}

        async def reload_all_specs() -> dict[str, Any]:

            """Ricarica tutte le specifiche OpenAPI.    async def _create_mcp_from_spec(self, spec: OpenAPISpec) -> None:

        """Crea un server MCP da una specifica OpenAPI.

            Returns:

                Risultato dell'operazione        Args:

            """            spec: Specifica OpenAPI da convertire

            await self.reload_specs()        """

            return {"status": "success", "message": "All specs reloaded"}        try:

            # Crea un client HTTP per le chiamate API

    async def _create_mcp_from_spec(self, spec: OpenAPISpec) -> None:            base_url = spec.base_url if spec.base_url else ""

        """Crea un server MCP da una specifica OpenAPI.            client = httpx.AsyncClient(base_url=base_url, timeout=30.0)



        Args:            # Crea un server MCP dalla specifica OpenAPI

            spec: Specifica OpenAPI da convertire            # Usa il nuovo parser sperimentale per migliori performance

        """            openapi_mcp = FastMCP.from_openapi(

        start_time = time.time()                openapi_spec=spec.spec_data,

        try:                client=client,

            # Crea un client HTTP per le chiamate API                name=f"{spec.name} API",

            base_url = spec.base_url if spec.base_url else ""            )

            client = httpx.AsyncClient(base_url=base_url, timeout=30.0)

            # Aggiungi il server come composizione nel server principale

            # Crea un server MCP dalla specifica OpenAPI            # Usa import_server per copiare i componenti con prefisso

            # Usa il nuovo parser sperimentale per migliori performance            await self.mcp.import_server(openapi_mcp, prefix=spec.name)

            openapi_mcp = FastMCP.from_openapi(            self._mcp_servers[spec.name] = openapi_mcp

                openapi_spec=spec.spec_data,

                client=client,            logger.info(

                name=f"{spec.name} API",                f"Created MCP server for OpenAPI spec '{spec.name}' "

            )                f"with {len(spec.spec_data.get('paths', {}))} endpoints"

            )

            # Aggiungi il server come composizione nel server principale

            # Usa import_server per copiare i componenti con prefisso        except Exception as e:

            await self.mcp.import_server(openapi_mcp, prefix=spec.name)            logger.error(f"Failed to create MCP server from spec '{spec.name}': {e}")

            self._mcp_servers[spec.name] = openapi_mcp            raise



            # Metriche    async def load_specs_from_directory(self, directory: Path | None = None) -> None:

            if METRICS_ENABLED and metrics:        """Carica tutte le specifiche OpenAPI da una directory.

                duration = time.time() - start_time

                metrics.spec_load_duration_seconds.labels(spec_name=spec.name).observe(        Args:

                    duration            directory: Directory contenente le specifiche (default: self.watch_dir)

                )        """

                metrics.specs_loaded_total.labels(spec_name=spec.name).inc()        directory = directory or self.watch_dir

        if not directory.exists():

            logger.info(            logger.warning(f"OpenAPI specs directory not found: {directory}")

                f"Created MCP server for OpenAPI spec '{spec.name}' "            return

                f"with {len(spec.spec_data.get('paths', {}))} endpoints"

            )        logger.info(f"Loading OpenAPI specs from: {directory}")



        except Exception as e:        for spec_file in directory.glob("*.yaml"):

            # Metriche errori            try:

            if METRICS_ENABLED and metrics:                name = spec_file.stem

                metrics.specs_errors_total.labels(                spec = self.openapi_manager.load_spec(name, str(spec_file))

                    spec_name=spec.name, error_type=type(e).__name__                await self._create_mcp_from_spec(spec)

                ).inc()                logger.info(f"Loaded OpenAPI spec: {name}")

            except Exception as e:

            logger.error(f"Failed to create MCP server from spec '{spec.name}': {e}")                logger.error(f"Failed to load spec from {spec_file}: {e}")

            raise

        for spec_file in directory.glob("*.json"):

    async def load_specs_from_directory(self, directory: Path | None = None) -> None:            try:

        """Carica tutte le specifiche OpenAPI da una directory.                name = spec_file.stem

                spec = self.openapi_manager.load_spec(name, str(spec_file))

        Args:                await self._create_mcp_from_spec(spec)

            directory: Directory contenente le specifiche (default: self.watch_dir)                logger.info(f"Loaded OpenAPI spec: {name}")

        """            except Exception as e:

        directory = directory or self.watch_dir                logger.error(f"Failed to load spec from {spec_file}: {e}")

        if not directory.exists():

            logger.warning(f"OpenAPI specs directory not found: {directory}")    async def reload_specs(self) -> None:

            return        """Ricarica tutte le specifiche OpenAPI dalla directory."""

        logger.info("Reloading all OpenAPI specs...")

        logger.info(f"Loading OpenAPI specs from: {directory}")

                    # Metriche

        for spec_file in directory.glob("*.yaml"):            if METRICS_ENABLED and metrics:

            try:                duration = time.time() - start_time

                name = spec_file.stem                metrics.spec_load_duration_seconds.labels(spec_name=spec.name).observe(

                spec = self.openapi_manager.load_spec(name, str(spec_file))                    duration

                await self._create_mcp_from_spec(spec)                )

                logger.info(f"Loaded OpenAPI spec: {name}")                metrics.specs_loaded_total.labels(spec_name=spec.name).inc()

            except Exception as e:

                logger.error(f"Failed to load spec from {spec_file}: {e}")    def start_file_watcher(self) -> None:

        """Avvia il file watcher per il hot reload."""

        for spec_file in directory.glob("*.json"):        if not self.enable_file_watcher:

            try:            return

                name = spec_file.stem

                spec = self.openapi_manager.load_spec(name, str(spec_file))        from watchdog.observers import Observer

                await self._create_mcp_from_spec(spec)

                logger.info(f"Loaded OpenAPI spec: {name}")        observer = Observer()

            except Exception as e:        event_handler = OpenAPIWatcher(self)

                logger.error(f"Failed to load spec from {spec_file}: {e}")        observer.schedule(event_handler, str(self.watch_dir), recursive=False)

        observer.start()

    async def reload_specs(self) -> None:        self._observer = observer

        """Ricarica tutte le specifiche OpenAPI dalla directory."""        logger.info(f"Started file watcher on: {self.watch_dir}")

        logger.info("Reloading all OpenAPI specs...")

    def stop_file_watcher(self) -> None:

        # Metriche        """Ferma il file watcher."""

        if METRICS_ENABLED and metrics:        if self._observer and hasattr(self._observer, "stop"):

            metrics.specs_reload_total.inc()            self._observer.stop()  # type: ignore[attr-defined]

            self._observer.join()  # type: ignore[attr-defined]

        # Rimuovi i server esistenti            logger.info("Stopped file watcher")

        self._mcp_servers.clear()

        self.openapi_manager.clear()    async def start(self) -> None:

        """Avvia il server e carica le specifiche."""

        # Ricarica le specs        logger.info("Starting MCP Server...")

        await self.load_specs_from_directory(self.watch_dir)

        # Carica le specifiche dalla directory

        # Aggiorna metrica active_specs        await self.load_specs_from_directory(self.watch_dir)

        if METRICS_ENABLED and metrics:

            metrics.active_specs.set(len(self._mcp_servers))                        # Aggiorna metriche

        if METRICS_ENABLED and metrics:

        logger.info("Specs reloaded successfully")            metrics.active_specs.set(len(self._mcp_servers))



    def start_file_watcher(self) -> None:        # Start file watcher if enabled

        """Avvia il file watcher per il hot reload."""        if self.enable_file_watcher:

        if not self.enable_file_watcher:            self.start_file_watcher()

            return

        logger.info("MCP Server started successfully")

        from watchdog.observers import Observer

    async def shutdown(self) -> None:

        observer = Observer()        """Shutdown del server."""

        event_handler = OpenAPIWatcher(self)        self.stop_file_watcher()

        observer.schedule(event_handler, str(self.watch_dir), recursive=False)        self.openapi_manager.close()

        observer.start()        logger.info("MCP Server shutdown complete")

        self._observer = observer

        logger.info(f"Started file watcher on: {self.watch_dir}")    def run(

        self,

    def stop_file_watcher(self) -> None:        transport: Literal["stdio", "http", "sse", "streamable-http"] = "stdio",

        """Ferma il file watcher."""    ) -> None:

        if self._observer and hasattr(self._observer, "stop"):        """Esegue il server MCP.

            self._observer.stop()  # type: ignore[attr-defined]

            self._observer.join()  # type: ignore[attr-defined]        Args:

            logger.info("Stopped file watcher")            transport: Tipo di trasporto ('stdio', 'sse', o 'streamable-http')

        """

    async def start(self) -> None:        # Setup iniziale

        """Avvia il server e carica le specifiche."""        asyncio.run(self.start())

        logger.info("Starting MCP Server...")

        try:

        # Carica le specifiche dalla directory            # Esegui il server con il trasporto specificato

        await self.load_specs_from_directory(self.watch_dir)            self.mcp.run(transport=transport)

        finally:

        # Aggiorna metriche            # Cleanup

        if METRICS_ENABLED and metrics:            asyncio.run(self.shutdown())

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
