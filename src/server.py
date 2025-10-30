"""MCP Server con supporto per OpenAPI dinamico.""""""MCP Server con supporto per OpenAPI dinamico.""""""MCP Server con supporto per OpenAPI dinamico."""



import asyncio

import logging

import timeimport asyncioimport asyncio

from pathlib import Path

from typing import TYPE_CHECKING, Any, Literalimport loggingimport logging



import httpximport timefrom pathlib import Path

from fastmcp import FastMCP

from watchdog.events import FileSystemEvent, FileSystemEventHandlerfrom pathlib import Pathfrom typing import TYPE_CHECKING, Any, Literal



from src.openapi_manager import OpenAPIManager, OpenAPISpecfrom typing import TYPE_CHECKING, Any, Literal



if TYPE_CHECKING:import httpx

    from watchdog.observers import Observer

import httpxfrom fastmcp import FastMCP

# Import metriche (opzionale)

try:from fastmcp import FastMCPfrom watchdog.events import FileSystemEvent, FileSystemEventHandler

    from src import metrics

from watchdog.events import FileSystemEvent, FileSystemEventHandler

    METRICS_ENABLED = True

except ImportError:from src.openapi_manager import OpenAPIManager, OpenAPISpec

    METRICS_ENABLED = False

    metrics = None  # type: ignore[assignment]from src.openapi_manager import OpenAPIManager, OpenAPISpec



# Configurazione loggingif TYPE_CHECKING:

logging.basicConfig(

    level=logging.INFO,if TYPE_CHECKING:    from watchdog.observers import Observer

    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",

)    from watchdog.observers import Observer

logger = logging.getLogger(__name__)

# Import metriche (opzionale)



class OpenAPIWatcher(FileSystemEventHandler):# Import metriche (opzionale)try:

    """Watcher per rilevare modifiche ai file OpenAPI."""

try:    from src import metrics  # type: ignore[import-not-found]

    def __init__(self, server: "DynamicOpenAPIMCPServer") -> None:

        """Inizializza il watcher.    from src import metrics



        Args:    METRICS_ENABLED = True

            server: Server MCP da aggiornare quando cambiano le specifiche

        """    METRICS_ENABLED = Trueexcept ImportError:

        self.server = server

        super().__init__()except ImportError:    METRICS_ENABLED = False



    def on_modified(self, event: FileSystemEvent) -> None:    METRICS_ENABLED = False    metrics = None  # type: ignore[assignment]

        """Gestisce la modifica di un file.

    metrics = None  # type: ignore[assignment]

        Args:

            event: Evento del file system# Configurazione logging

        """

        if event.is_directory:# Configurazione logginglogging.basicConfig(

            return

logging.basicConfig(    level=logging.INFO,

        # Se non è un file o non è YAML/JSON, ignora

        path = Path(str(event.src_path))    level=logging.INFO,    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",

        if path.suffix.lower() not in [".yaml", ".yml", ".json"]:

            return    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",)



        logger.info(f"Detected change in OpenAPI spec: {path}"))logger = logging.getLogger(__name__)

        # Schedula il reload in modo async-safe

        task = asyncio.create_task(self.server.reload_specs())logger = logging.getLogger(__name__)

        # Store reference to prevent garbage collection

        self.server._reload_tasks.add(task)

        task.add_done_callback(self.server._reload_tasks.discard)

class OpenAPIWatcher(FileSystemEventHandler):



class DynamicOpenAPIMCPServer:class OpenAPIWatcher(FileSystemEventHandler):    """Watcher per rilevare modifiche ai file OpenAPI."""

    """Server MCP che supporta OpenAPI dinamico con hot reload."""

    """Watcher per rilevare modifiche ai file OpenAPI."""

    def __init__(

        self,    def __init__(self, server: "DynamicOpenAPIMCPServer") -> None:

        name: str = "Dynamic OpenAPI MCP Server",

        watch_dir: Path | None = None,    def __init__(self, server: "DynamicOpenAPIMCPServer") -> None:        """Inizializza il watcher.

        enable_file_watcher: bool = True,

    ) -> None:        """Inizializza il watcher.

        """Inizializza il server MCP.

        Args:

        Args:

            name: Nome del server MCP        Args:            server: Server MCP da aggiornare quando cambiano le specifiche

            watch_dir: Directory da monitorare per modifiche OpenAPI

            enable_file_watcher: Abilita il monitoraggio automatico dei file            server: Server MCP da aggiornare quando cambiano le specifiche        """

        """

        self.mcp = FastMCP(name)        """        self.server = server

        self.openapi_manager = OpenAPIManager()

        self.watch_dir = watch_dir or Path.cwd() / "openapi_specs"        self.server = server        super().__init__()

        self.watch_dir.mkdir(exist_ok=True)

        self.enable_file_watcher = enable_file_watcher        super().__init__()

        self._observer: object | None = None

        self._mcp_servers: dict[str, FastMCP] = {}    def on_modified(self, event: FileSystemEvent) -> None:

        self._reload_tasks: set[asyncio.Task[None]] = set()

    def on_modified(self, event: FileSystemEvent) -> None:        """Gestisce la modifica di un file.

        # Registra i tool MCP di base

        self._register_management_tools()        """Gestisce la modifica di un file.



        logger.info(f"Initialized {name}")        Args:



    @property        Args:            event: Evento del file system

    def observer(self) -> object | None:

        """Property per compatibilità con i test."""            event: Evento del file system        """

        return self._observer

        """        if event.is_directory:

    def _register_management_tools(self) -> None:

        """Registra i tool per la gestione dinamica delle specifiche OpenAPI."""        if event.is_directory:            return



        @self.mcp.tool()            return

        async def load_openapi_spec(

            name: str, source: str, base_url: str | None = None        # Se non è un file o non è YAML/JSON, ignora

        ) -> dict[str, Any]:

            """Carica una nuova specifica OpenAPI e la rende disponibile come MCP tools.        # Se non è un file o non è YAML/JSON, ignora        path = Path(str(event.src_path))



            Args:        path = Path(str(event.src_path))        if path.suffix.lower() not in [".yaml", ".yml", ".json"]:

                name: Nome identificativo della specifica

                source: URL o path al file della specifica OpenAPI        if path.suffix.lower() not in [".yaml", ".yml", ".json"]:            return

                base_url: URL base per le chiamate API (opzionale)

            return

            Returns:

                Informazioni sulla specifica caricata        logger.info(f"Detected change in OpenAPI spec: {path}")

            """

            try:        logger.info(f"Detected change in OpenAPI spec: {path}")        # Schedula il reload in modo async-safe

                spec = self.openapi_manager.load_spec(

                    name, source, base_url, force_reload=True        # Schedula il reload in modo async-safe        task = asyncio.create_task(self.server.reload_specs())

                )

                await self._create_mcp_from_spec(spec)        task = asyncio.create_task(self.server.reload_specs())        # Store reference to prevent garbage collection

                return {

                    "status": "success",        # Store reference to prevent garbage collection        self.server._reload_tasks.add(task)

                    "name": spec.name,

                    "source": spec.source,        self.server._reload_tasks.add(task)        task.add_done_callback(self.server._reload_tasks.discard)

                    "base_url": spec.base_url,

                    "endpoints": len(spec.spec_data.get("paths", {})),        task.add_done_callback(self.server._reload_tasks.discard)

                }

            except Exception as e:

                logger.error(f"Failed to load OpenAPI spec: {e}")

                return {"status": "error", "message": str(e)}class DynamicOpenAPIMCPServer:



        @self.mcp.tool()class DynamicOpenAPIMCPServer:    """Server MCP che supporta OpenAPI dinamico con hot reload."""

        def list_openapi_specs() -> dict[str, list[str]]:

            """Elenca tutte le specifiche OpenAPI caricate.    """Server MCP che supporta OpenAPI dinamico con hot reload."""



            Returns:    def __init__(

                Lista dei nomi delle specifiche caricate

            """    def __init__(        self,

            specs = self.openapi_manager.list_specs()

            return {"specs": specs}        self,        name: str = "Dynamic OpenAPI MCP Server",



        @self.mcp.tool()        name: str = "Dynamic OpenAPI MCP Server",        watch_dir: Path | None = None,

        def get_openapi_spec_info(name: str) -> dict[str, Any]:

            """Ottiene informazioni dettagliate su una specifica OpenAPI.        watch_dir: Path | None = None,        enable_file_watcher: bool = True,



            Args:        enable_file_watcher: bool = True,    ) -> None:

                name: Nome della specifica

    ) -> None:        """Inizializza il server MCP.

            Returns:

                Informazioni sulla specifica        """Inizializza il server MCP.

            """

            spec = self.openapi_manager.get_spec(name)        Args:

            if not spec:

                return {"status": "error", "message": f"Spec '{name}' not found"}        Args:            name: Nome del server MCP



            return {            name: Nome del server MCP            watch_dir: Directory da monitorare per modifiche OpenAPI

                "status": "success",

                "name": spec.name,            watch_dir: Directory da monitorare per modifiche OpenAPI            enable_file_watcher: Abilita il monitoraggio automatico dei file

                "source": spec.source,

                "is_url": spec.is_url,            enable_file_watcher: Abilita il monitoraggio automatico dei file        """

                "base_url": spec.base_url,

                "endpoints": len(spec.spec_data.get("paths", {})),        """        self.mcp = FastMCP(name)

                "version": spec.spec_data.get("info", {}).get("version"),

                "title": spec.spec_data.get("info", {}).get("title"),        self.mcp = FastMCP(name)        self.openapi_manager = OpenAPIManager()

            }

        self.openapi_manager = OpenAPIManager()        self.watch_dir = watch_dir or Path.cwd() / "openapi_specs"

        @self.mcp.tool()

        async def remove_openapi_spec(name: str) -> dict[str, Any]:        self.watch_dir = watch_dir or Path.cwd() / "openapi_specs"        self.watch_dir.mkdir(exist_ok=True)

            """Rimuove una specifica OpenAPI caricata.

        self.watch_dir.mkdir(exist_ok=True)        self.enable_file_watcher = enable_file_watcher

            Args:

                name: Nome della specifica da rimuovere        self.enable_file_watcher = enable_file_watcher        self._observer: object | None = None



            Returns:        self._observer: object | None = None        self._mcp_servers: dict[str, FastMCP] = {}

                Risultato dell'operazione

            """        self._mcp_servers: dict[str, FastMCP] = {}        self._reload_tasks: set[asyncio.Task[None]] = set()

            if self.openapi_manager.remove_spec(name):

                if name in self._mcp_servers:        self._reload_tasks: set[asyncio.Task[None]] = set()    

                    del self._mcp_servers[name]

    @property

                # Aggiorna metriche

                if METRICS_ENABLED and metrics:        # Registra i tool MCP di base    def observer(self) -> object | None:

                    metrics.active_specs.set(len(self._mcp_servers))

        self._register_management_tools()        """Property per compatibilità."""

                return {"status": "success", "message": f"Removed spec '{name}'"}

            return {"status": "error", "message": f"Spec '{name}' not found"}        return self._observer



        @self.mcp.tool()        logger.info(f"Initialized {name}")

        async def reload_all_specs() -> dict[str, Any]:

            """Ricarica tutte le specifiche OpenAPI.        # Registra i tool MCP di base



            Returns:    @property        self._register_management_tools()

                Risultato dell'operazione

            """    def observer(self) -> object | None:

            await self.reload_specs()

            return {"status": "success", "message": "All specs reloaded"}        """Property per compatibilità con i test."""        logger.info(f"Initialized {name}")



    async def _create_mcp_from_spec(self, spec: OpenAPISpec) -> None:        return self._observer

        """Crea un server MCP da una specifica OpenAPI.

    def _register_management_tools(self) -> None:

        Args:

            spec: Specifica OpenAPI da convertire    def _register_management_tools(self) -> None:        """Registra i tool per la gestione dinamica delle specifiche OpenAPI."""

        """

        start_time = time.time()        """Registra i tool per la gestione dinamica delle specifiche OpenAPI."""

        try:

            # Crea un client HTTP per le chiamate API        @self.mcp.tool()

            base_url = spec.base_url if spec.base_url else ""

            client = httpx.AsyncClient(base_url=base_url, timeout=30.0)        @self.mcp.tool()        async def load_openapi_spec(



            # Crea un server MCP dalla specifica OpenAPI        async def load_openapi_spec(            name: str, source: str, base_url: str | None = None

            # Usa il nuovo parser sperimentale per migliori performance

            openapi_mcp = FastMCP.from_openapi(            name: str, source: str, base_url: str | None = None        ) -> dict[str, Any]:

                openapi_spec=spec.spec_data,

                client=client,        ) -> dict[str, Any]:            """Carica una nuova specifica OpenAPI e la rende disponibile come MCP tools.

                name=f"{spec.name} API",

            )            """Carica una nuova specifica OpenAPI e la rende disponibile come MCP tools.



            # Aggiungi il server come composizione nel server principale            Args:

            # Usa import_server per copiare i componenti con prefisso

            await self.mcp.import_server(openapi_mcp, prefix=spec.name)            Args:                name: Nome identificativo della specifica

            self._mcp_servers[spec.name] = openapi_mcp

                name: Nome identificativo della specifica                source: URL o path al file della specifica OpenAPI

            # Metriche

            if METRICS_ENABLED and metrics:                source: URL o path al file della specifica OpenAPI                base_url: URL base per le chiamate API (opzionale)

                duration = time.time() - start_time

                metrics.spec_load_duration_seconds.labels(spec_name=spec.name).observe(                base_url: URL base per le chiamate API (opzionale)

                    duration

                )            Returns:

                metrics.specs_loaded_total.labels(spec_name=spec.name).inc()

            Returns:                Informazioni sulla specifica caricata

            logger.info(

                f"Created MCP server for OpenAPI spec '{spec.name}' "                Informazioni sulla specifica caricata            """

                f"with {len(spec.spec_data.get('paths', {}))} endpoints"

            )            """            try:



        except Exception as e:            try:                spec = self.openapi_manager.load_spec(name, source, base_url, force_reload=True)

            # Metriche errori

            if METRICS_ENABLED and metrics:                spec = self.openapi_manager.load_spec(                await self._create_mcp_from_spec(spec)

                metrics.specs_errors_total.labels(

                    spec_name=spec.name, error_type=type(e).__name__                    name, source, base_url, force_reload=True                return {

                ).inc()

                )                    "status": "success",

            logger.error(f"Failed to create MCP server from spec '{spec.name}': {e}")

            raise                await self._create_mcp_from_spec(spec)                    "name": spec.name,



    async def load_specs_from_directory(self, directory: Path | None = None) -> None:                return {                    "source": spec.source,

        """Carica tutte le specifiche OpenAPI da una directory.

                    "status": "success",                    "base_url": spec.base_url,

        Args:

            directory: Directory contenente le specifiche (default: self.watch_dir)                    "name": spec.name,                    "endpoints": len(spec.spec_data.get("paths", {})),

        """

        directory = directory or self.watch_dir                    "source": spec.source,                }

        if not directory.exists():

            logger.warning(f"OpenAPI specs directory not found: {directory}")                    "base_url": spec.base_url,            except Exception as e:

            return

                    "endpoints": len(spec.spec_data.get("paths", {})),                logger.error(f"Failed to load OpenAPI spec: {e}")

        logger.info(f"Loading OpenAPI specs from: {directory}")

                }                return {"status": "error", "message": str(e)}

        for spec_file in directory.glob("*.yaml"):

            try:            except Exception as e:

                name = spec_file.stem

                spec = self.openapi_manager.load_spec(name, str(spec_file))                logger.error(f"Failed to load OpenAPI spec: {e}")        @self.mcp.tool()

                await self._create_mcp_from_spec(spec)

                logger.info(f"Loaded OpenAPI spec: {name}")                return {"status": "error", "message": str(e)}        def list_openapi_specs() -> dict[str, list[str]]:

            except Exception as e:

                logger.error(f"Failed to load spec from {spec_file}: {e}")            """Elenca tutte le specifiche OpenAPI caricate.



        for spec_file in directory.glob("*.json"):        @self.mcp.tool()

            try:

                name = spec_file.stem        def list_openapi_specs() -> dict[str, list[str]]:            Returns:

                spec = self.openapi_manager.load_spec(name, str(spec_file))

                await self._create_mcp_from_spec(spec)            """Elenca tutte le specifiche OpenAPI caricate.                Lista dei nomi delle specifiche caricate

                logger.info(f"Loaded OpenAPI spec: {name}")

            except Exception as e:            """

                logger.error(f"Failed to load spec from {spec_file}: {e}")

            Returns:            specs = self.openapi_manager.list_specs()

    async def reload_specs(self) -> None:

        """Ricarica tutte le specifiche OpenAPI dalla directory."""                Lista dei nomi delle specifiche caricate            return {"specs": specs}

        logger.info("Reloading all OpenAPI specs...")

            """

        # Metriche

        if METRICS_ENABLED and metrics:            specs = self.openapi_manager.list_specs()        @self.mcp.tool()

            metrics.specs_reload_total.inc()

            return {"specs": specs}        def get_openapi_spec_info(name: str) -> dict[str, Any]:

        # Rimuovi i server esistenti

        self._mcp_servers.clear()            """Ottiene informazioni dettagliate su una specifica OpenAPI.

        self.openapi_manager.clear()

        @self.mcp.tool()

        # Ricarica le specs

        await self.load_specs_from_directory(self.watch_dir)        def get_openapi_spec_info(name: str) -> dict[str, Any]:            Args:



        # Aggiorna metrica active_specs            """Ottiene informazioni dettagliate su una specifica OpenAPI.                name: Nome della specifica

        if METRICS_ENABLED and metrics:

            metrics.active_specs.set(len(self._mcp_servers))



        logger.info("Specs reloaded successfully")            Args:            Returns:



    def start_file_watcher(self) -> None:                name: Nome della specifica                Informazioni sulla specifica

        """Avvia il file watcher per il hot reload."""

        if not self.enable_file_watcher:            """

            return

            Returns:            spec = self.openapi_manager.get_spec(name)

        from watchdog.observers import Observer

                Informazioni sulla specifica            if not spec:

        observer = Observer()

        event_handler = OpenAPIWatcher(self)            """                return {"status": "error", "message": f"Spec '{name}' not found"}

        observer.schedule(event_handler, str(self.watch_dir), recursive=False)

        observer.start()            spec = self.openapi_manager.get_spec(name)

        self._observer = observer

        logger.info(f"Started file watcher on: {self.watch_dir}")            if not spec:            return {



    def stop_file_watcher(self) -> None:                return {"status": "error", "message": f"Spec '{name}' not found"}                "status": "success",

        """Ferma il file watcher."""

        if self._observer and hasattr(self._observer, "stop"):                "name": spec.name,

            self._observer.stop()  # type: ignore[attr-defined]

            self._observer.join()  # type: ignore[attr-defined]            return {                "source": spec.source,

            logger.info("Stopped file watcher")

                "status": "success",                "is_url": spec.is_url,

    async def start(self) -> None:

        """Avvia il server e carica le specifiche."""                "name": spec.name,                "base_url": spec.base_url,

        logger.info("Starting MCP Server...")

                "source": spec.source,                "endpoints": len(spec.spec_data.get("paths", {})),

        # Carica le specifiche dalla directory

        await self.load_specs_from_directory(self.watch_dir)                "is_url": spec.is_url,                "version": spec.spec_data.get("info", {}).get("version"),



        # Aggiorna metriche                "base_url": spec.base_url,                "title": spec.spec_data.get("info", {}).get("title"),

        if METRICS_ENABLED and metrics:

            metrics.active_specs.set(len(self._mcp_servers))                "endpoints": len(spec.spec_data.get("paths", {})),            }



        # Start file watcher if enabled                "version": spec.spec_data.get("info", {}).get("version"),

        if self.enable_file_watcher:

            self.start_file_watcher()                "title": spec.spec_data.get("info", {}).get("title"),        @self.mcp.tool()



        logger.info("MCP Server started successfully")            }        async def remove_openapi_spec(name: str) -> dict[str, Any]:



    async def shutdown(self) -> None:            """Rimuove una specifica OpenAPI caricata.

        """Shutdown del server."""

        self.stop_file_watcher()        @self.mcp.tool()

        self.openapi_manager.close()

        logger.info("MCP Server shutdown complete")        async def remove_openapi_spec(name: str) -> dict[str, Any]:            Args:



    def run(            """Rimuove una specifica OpenAPI caricata.                name: Nome della specifica da rimuovere

        self,

        transport: Literal["stdio", "http", "sse", "streamable-http"] = "stdio",

    ) -> None:

        """Esegue il server MCP.            Args:            Returns:



        Args:                name: Nome della specifica da rimuovere                Risultato dell'operazione

            transport: Tipo di trasporto ('stdio', 'sse', o 'streamable-http')

        """            """

        # Setup iniziale

        asyncio.run(self.start())            Returns:            if self.openapi_manager.remove_spec(name):



        try:                Risultato dell'operazione                if name in self._mcp_servers:

            # Esegui il server con il trasporto specificato

            self.mcp.run(transport=transport)            """                    del self._mcp_servers[name]

        finally:

            # Cleanup            if self.openapi_manager.remove_spec(name):                return {"status": "success", "message": f"Removed spec '{name}'"}

            asyncio.run(self.shutdown())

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
