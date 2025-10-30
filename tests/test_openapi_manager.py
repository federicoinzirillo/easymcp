"""Test per il modulo openapi_manager."""

from pathlib import Path

import pytest

from src.openapi_manager import OpenAPIManager


@pytest.fixture
def manager() -> OpenAPIManager:
    """Fixture per creare un OpenAPIManager."""
    return OpenAPIManager()


@pytest.fixture
def example_spec_path() -> Path:
    """Fixture per il path della specifica di esempio."""
    return Path(__file__).parent.parent / "openapi_specs" / "example.yaml"


def test_openapi_manager_initialization(manager: OpenAPIManager) -> None:
    """Test inizializzazione del manager."""
    assert manager.cache_dir.exists()
    assert len(manager.specs) == 0


def test_load_spec_from_file(manager: OpenAPIManager, example_spec_path: Path) -> None:
    """Test caricamento specifica da file."""
    if not example_spec_path.exists():
        pytest.skip("Example spec file not found")

    spec = manager.load_spec("example", str(example_spec_path))

    assert spec.name == "example"
    assert spec.source == str(example_spec_path)
    assert not spec.is_url
    assert "paths" in spec.spec_data
    assert spec.base_url is not None


def test_list_specs(manager: OpenAPIManager, example_spec_path: Path) -> None:
    """Test listing delle specifiche."""
    if not example_spec_path.exists():
        pytest.skip("Example spec file not found")

    manager.load_spec("example", str(example_spec_path))
    specs = manager.list_specs()

    assert len(specs) == 1
    assert "example" in specs


def test_get_spec(manager: OpenAPIManager, example_spec_path: Path) -> None:
    """Test recupero di una specifica."""
    if not example_spec_path.exists():
        pytest.skip("Example spec file not found")

    manager.load_spec("example", str(example_spec_path))
    spec = manager.get_spec("example")

    assert spec is not None
    assert spec.name == "example"


def test_remove_spec(manager: OpenAPIManager, example_spec_path: Path) -> None:
    """Test rimozione di una specifica."""
    if not example_spec_path.exists():
        pytest.skip("Example spec file not found")

    manager.load_spec("example", str(example_spec_path))
    assert len(manager.list_specs()) == 1

    result = manager.remove_spec("example")
    assert result is True
    assert len(manager.list_specs()) == 0


def test_load_nonexistent_file(manager: OpenAPIManager) -> None:
    """Test caricamento di un file inesistente."""
    with pytest.raises(ValueError):
        manager.load_spec("nonexistent", "/path/to/nonexistent.yaml")
