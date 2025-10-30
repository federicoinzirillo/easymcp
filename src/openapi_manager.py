"""Gestore per il caricamento dinamico delle specifiche OpenAPI."""

import logging
from pathlib import Path
from typing import Any

import httpx
import yaml
from pydantic import BaseModel, Field, ValidationError

logger = logging.getLogger(__name__)


class OpenAPISpec(BaseModel):
    """Modello per una specifica OpenAPI."""

    name: str = Field(description="Nome identificativo della specifica")
    source: str = Field(description="URL o path al file della specifica OpenAPI")
    is_url: bool = Field(default=False, description="Indica se la source è un URL")
    spec_data: dict[str, Any] = Field(default_factory=dict, description="Dati della spec")
    base_url: str | None = Field(
        default=None, description="URL base per le chiamate API (se diverso dalla spec)"
    )


class OpenAPIManager:
    """Manager per caricare e gestire specifiche OpenAPI dinamicamente."""

    def __init__(self, cache_dir: Path | None = None) -> None:
        """Inizializza il manager OpenAPI.

        Args:
            cache_dir: Directory per la cache delle specifiche scaricate
        """
        self.cache_dir = cache_dir or Path.cwd() / ".openapi_cache"
        self.cache_dir.mkdir(exist_ok=True)
        self.specs: dict[str, OpenAPISpec] = {}
        self._http_client = httpx.Client(timeout=30.0)

    def _load_from_file(self, path: Path) -> dict[str, Any]:
        """Carica una specifica da file locale.

        Args:
            path: Percorso al file OpenAPI (JSON o YAML)

        Returns:
            Dati della specifica OpenAPI

        Raises:
            FileNotFoundError: Se il file non esiste
            ValueError: Se il file non può essere parsato
        """
        if not path.exists():
            raise FileNotFoundError(f"OpenAPI spec file not found: {path}")

        content = path.read_text()
        try:
            return yaml.safe_load(content)
        except yaml.YAMLError as e:
            raise ValueError(f"Failed to parse OpenAPI spec from {path}: {e}") from e

    def _load_from_url(self, url: str, cache_name: str | None = None) -> dict[str, Any]:
        """Carica una specifica da URL remoto.

        Args:
            url: URL della specifica OpenAPI
            cache_name: Nome per la cache (opzionale)

        Returns:
            Dati della specifica OpenAPI

        Raises:
            httpx.HTTPError: Se il download fallisce
            ValueError: Se la risposta non può essere parsata
        """
        try:
            response = self._http_client.get(url)
            response.raise_for_status()

            # Prova a parsare come JSON, poi come YAML
            try:
                spec_data = response.json()
            except ValueError:
                spec_data = yaml.safe_load(response.text)

            # Cache della spec scaricata
            if cache_name:
                cache_path = self.cache_dir / f"{cache_name}.yaml"
                cache_path.write_text(yaml.dump(spec_data))
                logger.info(f"Cached OpenAPI spec from {url} to {cache_path}")

            return spec_data

        except httpx.HTTPError as e:
            raise ValueError(f"Failed to fetch OpenAPI spec from {url}: {e}") from e

    def load_spec(
        self,
        name: str,
        source: str,
        base_url: str | None = None,
        force_reload: bool = False,
    ) -> OpenAPISpec:
        """Carica o ricarica una specifica OpenAPI.

        Args:
            name: Nome identificativo della specifica
            source: URL o path al file della specifica
            base_url: URL base per le chiamate API (opzionale)
            force_reload: Forza il ricaricamento anche se già in cache

        Returns:
            OpenAPISpec caricata

        Raises:
            ValueError: Se la specifica non può essere caricata
        """
        # Check se già caricata e non force reload
        if name in self.specs and not force_reload:
            logger.info(f"Using cached OpenAPI spec: {name}")
            return self.specs[name]

        # Determina se è URL o file
        is_url = source.startswith(("http://", "https://"))

        try:
            if is_url:
                logger.info(f"Loading OpenAPI spec from URL: {source}")
                spec_data = self._load_from_url(source, cache_name=name)
            else:
                logger.info(f"Loading OpenAPI spec from file: {source}")
                spec_data = self._load_from_file(Path(source))

            # Estrai base_url dalla spec se non fornito
            if not base_url and "servers" in spec_data and spec_data["servers"]:
                base_url = spec_data["servers"][0].get("url")

            spec = OpenAPISpec(
                name=name, source=source, is_url=is_url, spec_data=spec_data, base_url=base_url
            )

            self.specs[name] = spec
            logger.info(f"Successfully loaded OpenAPI spec: {name}")
            return spec

        except (FileNotFoundError, ValueError, ValidationError) as e:
            logger.error(f"Failed to load OpenAPI spec '{name}': {e}")
            raise ValueError(f"Failed to load OpenAPI spec '{name}': {e}") from e

    def get_spec(self, name: str) -> OpenAPISpec | None:
        """Recupera una specifica caricata.

        Args:
            name: Nome della specifica

        Returns:
            OpenAPISpec se trovata, None altrimenti
        """
        return self.specs.get(name)

    def list_specs(self) -> list[str]:
        """Elenca tutte le specifiche caricate.

        Returns:
            Lista di nomi delle specifiche
        """
        return list(self.specs.keys())

    def remove_spec(self, name: str) -> bool:
        """Rimuove una specifica dalla cache.

        Args:
            name: Nome della specifica da rimuovere

        Returns:
            True se rimossa, False se non trovata
        """
        if name in self.specs:
            del self.specs[name]
            logger.info(f"Removed OpenAPI spec: {name}")
            return True
        return False

    def clear(self) -> None:
        """Rimuove tutte le specifiche dalla cache."""
        self.specs.clear()
        logger.info("Cleared all OpenAPI specs")

    def close(self) -> None:
        """Chiude le connessioni HTTP."""
        self._http_client.close()

    def __enter__(self) -> "OpenAPIManager":
        """Context manager entry."""
        return self

    def __exit__(self, *args: Any) -> None:
        """Context manager exit."""
        self.close()
