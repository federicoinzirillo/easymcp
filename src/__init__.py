"""EasyMCP - The easiest way to turn OpenAPI specs into MCP tools."""

from pathlib import Path

__version__ = "1.0.0"

# Directory per le specifiche OpenAPI
OPENAPI_SPECS_DIR = Path(__file__).parent.parent / "openapi_specs"
OPENAPI_SPECS_DIR.mkdir(exist_ok=True)
