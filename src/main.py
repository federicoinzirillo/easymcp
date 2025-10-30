"""Entry point per il server MCP con OpenAPI dinamico."""

import os
from pathlib import Path

from src.server import DynamicOpenAPIMCPServer

# Abilita il nuovo parser OpenAPI sperimentale per migliori performance
os.environ["FASTMCP_EXPERIMENTAL_ENABLE_NEW_OPENAPI_PARSER"] = "true"


def main() -> None:
    """Avvia il server MCP."""
    # Configura la directory per le specifiche OpenAPI
    specs_dir = Path(__file__).parent.parent / "openapi_specs"

    # Crea e avvia il server
    server = DynamicOpenAPIMCPServer(
        name="EasyMCP 🚀",
        watch_dir=specs_dir,
        enable_file_watcher=True,
    )

    # Esegui il server con trasporto stdio (default per MCP)
    server.run(transport="stdio")


if __name__ == "__main__":
    main()
