"""Test per i main entry points."""

from pathlib import Path
from unittest.mock import Mock, patch

import pytest

from src import main, main_http


class TestMain:
    """Test per src/main.py."""

    @patch("src.main.DynamicOpenAPIMCPServer")
    def test_main_creates_server(self, mock_server_class: Mock) -> None:
        """Test che main crei il server correttamente."""
        mock_server = Mock()
        mock_server_class.return_value = mock_server
        
        main.main()
        
        # Verifica che il server sia stato creato
        mock_server_class.assert_called_once()
        call_kwargs = mock_server_class.call_args[1]
        
        assert call_kwargs["name"] == "EasyMCP 🚀"
        assert call_kwargs["enable_file_watcher"] is True
        assert isinstance(call_kwargs["watch_dir"], Path)
        
        # Verifica che run sia stato chiamato
        mock_server.run.assert_called_once_with(transport="stdio")


class TestMainHTTP:
    """Test per src/main_http.py."""

    @patch("src.main_http.DynamicOpenAPIMCPServer")
    @patch.dict("os.environ", {}, clear=True)
    def test_main_http_default_config(self, mock_server_class: Mock) -> None:
        """Test main_http con configurazione di default."""
        mock_server = Mock()
        mock_server_class.return_value = mock_server
        
        main_http.main()
        
        # Verifica che il server sia stato creato
        mock_server_class.assert_called_once()
        call_kwargs = mock_server_class.call_args[1]
        
        assert call_kwargs["name"] == "EasyMCP 🚀 [Production]"
        assert call_kwargs["enable_file_watcher"] is True
        
        # Verifica che run sia stato chiamato con streamable-http
        mock_server.run.assert_called_once_with(transport="streamable-http")

    @patch("src.main_http.DynamicOpenAPIMCPServer")
    @patch.dict(
        "os.environ",
        {"HOST": "127.0.0.1", "PORT": "9000", "TRANSPORT": "sse"},
        clear=True,
    )
    def test_main_http_custom_config(self, mock_server_class: Mock) -> None:
        """Test main_http con configurazione custom."""
        mock_server = Mock()
        mock_server_class.return_value = mock_server
        
        main_http.main()
        
        # Verifica che run sia stato chiamato con transport custom
        mock_server.run.assert_called_once_with(transport="sse")

    @patch("src.main_http.DynamicOpenAPIMCPServer")
    @patch("builtins.print")
    @patch.dict(
        "os.environ",
        {"HOST": "0.0.0.0", "PORT": "8080", "TRANSPORT": "streamable-http"},
        clear=True,
    )
    def test_main_http_prints_config(
        self, mock_print: Mock, mock_server_class: Mock
    ) -> None:
        """Test che main_http stampi la configurazione."""
        mock_server = Mock()
        mock_server_class.return_value = mock_server
        
        main_http.main()
        
        # Verifica che print sia stato chiamato con il messaggio corretto
        mock_print.assert_called_once()
        call_args = mock_print.call_args[0][0]
        assert "0.0.0.0:8080" in call_args
        assert "streamable-http" in call_args
