"""Entry point per produzione con streamable HTTP."""

import os
from pathlib import Path

from src.server import DynamicOpenAPIMCPServer

# Abilita il nuovo parser OpenAPI sperimentale
os.environ["FASTMCP_EXPERIMENTAL_ENABLE_NEW_OPENAPI_PARSER"] = "true"


def main() -> None:
    """Avvia il server MCP in modalità HTTP."""
    # Configurazione da environment variables
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    transport = os.getenv("TRANSPORT", "streamable-http")
    
    # Directory specifiche
    specs_dir = Path(__file__).parent.parent / "openapi_specs"
    
    print(f"🚀 Starting EasyMCP on {host}:{port} with {transport} transport")
    
    # Crea server con configurazione produzione
    server = DynamicOpenAPIMCPServer(
        name="EasyMCP 🚀 [Production]",
        watch_dir=specs_dir,
        enable_file_watcher=True,  # Hot reload anche in produzione
    )
    
    # Avvia con streamable-http
    server.run(transport=transport)


if __name__ == "__main__":
    main()
