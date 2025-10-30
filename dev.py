#!/usr/bin/env python3
"""Script di sviluppo per avviare e testare il server MCP."""

import argparse
import subprocess
import sys
from pathlib import Path


def run_server() -> None:
    """Avvia il server MCP."""
    print("🚀 Starting MCP Server...")
    subprocess.run([sys.executable, "-m", "src.main"], check=False)


def run_tests() -> None:
    """Esegue i test del progetto."""
    print("🧪 Running tests...")
    subprocess.run(["uv", "run", "pytest", "-v"], check=False)


def run_lint() -> None:
    """Esegue il linting del codice."""
    print("🔍 Running linting...")
    subprocess.run(["uv", "run", "ruff", "check", "src/", "examples/", "tests/"], check=False)


def run_format() -> None:
    """Formatta il codice."""
    print("🎨 Formatting code...")
    subprocess.run(
        ["uv", "run", "ruff", "format", "src/", "examples/", "tests/"], check=False
    )


def run_typecheck() -> None:
    """Esegue il type checking."""
    print("🔎 Running type checking...")
    subprocess.run(["uv", "run", "mypy", "src/"], check=False)


def install_deps() -> None:
    """Installa le dipendenze."""
    print("📦 Installing dependencies...")
    subprocess.run(["uv", "sync", "--dev"], check=False)


def main() -> None:
    """Main entry point."""
    parser = argparse.ArgumentParser(description="MCP Server Development Tool")
    parser.add_argument(
        "command",
        choices=["server", "test", "lint", "format", "typecheck", "install"],
        help="Command to run",
    )

    args = parser.parse_args()

    commands = {
        "server": run_server,
        "test": run_tests,
        "lint": run_lint,
        "format": run_format,
        "typecheck": run_typecheck,
        "install": install_deps,
    }

    commands[args.command]()


if __name__ == "__main__":
    main()
