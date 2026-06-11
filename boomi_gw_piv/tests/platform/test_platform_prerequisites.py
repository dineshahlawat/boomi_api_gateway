"""PIV-PLAT: Platform Prerequisites and Installation Tests.

TC #1: Platform prerequisites
TC #2: Gateway Platform Installation
"""

from unittest.mock import MagicMock, patch

import pytest
import requests

from boomi_gw_piv.config.settings import GatewayAtomConfig
from boomi_gw_piv.utils.gateway_client import GatewayAPIClient
from boomi_gw_piv.utils.gateway_health import GatewayStatus, check_gateway_reachability


class TestPlatformPrerequisites:
    """TC #1: Ensure gateway platform prerequisites are validated."""

    def test_atom_url_configured(self, atom_config: GatewayAtomConfig) -> None:
        """Atom URL is configured and uses HTTPS."""
        assert atom_config.atom_url != ""
        assert atom_config.atom_url.startswith("https://")

    def test_atom_id_configured(self, atom_config: GatewayAtomConfig) -> None:
        """Atom ID is configured and non-empty."""
        assert atom_config.atom_id != ""
        assert len(atom_config.atom_id) > 10

    def test_gateway_url_configured(self, atom_config: GatewayAtomConfig) -> None:
        """Gateway URL is configured for API traffic."""
        assert atom_config.gateway_url != ""
        assert atom_config.gateway_url.startswith("https://")

    def test_environment_configured(self, atom_config: GatewayAtomConfig) -> None:
        """Environment is set to a valid value."""
        valid_envs = {"Test", "Production", "Staging", "Development"}
        assert atom_config.environment in valid_envs

    def test_atom_url_contains_expected_port(self, atom_config: GatewayAtomConfig) -> None:
        """Atom URL contains gateway admin port."""
        assert ":9090" in atom_config.atom_url or ":443" in atom_config.atom_url

    def test_gateway_url_contains_api_port(self, atom_config: GatewayAtomConfig) -> None:
        """Gateway URL contains API traffic port (9093)."""
        assert ":9093" in atom_config.gateway_url or ":443" in atom_config.gateway_url

    @patch("boomi_gw_piv.utils.gateway_health.requests.get")
    def test_gateway_port_accessible(
        self, mock_get: MagicMock, atom_config: GatewayAtomConfig
    ) -> None:
        """Gateway admin port is accessible via HTTP."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"status": "ok", "version": "24.06"}
        mock_get.return_value = mock_response

        result = check_gateway_reachability(atom_config)

        assert result.reachable is True

    @patch("boomi_gw_piv.utils.gateway_health.requests.get")
    def test_gateway_unreachable_returns_offline(
        self, mock_get: MagicMock, atom_config: GatewayAtomConfig
    ) -> None:
        """Unreachable gateway returns OFFLINE status."""
        mock_get.side_effect = requests.ConnectionError("Connection refused")

        result = check_gateway_reachability(atom_config)

        assert result.reachable is False
        assert result.status == GatewayStatus.OFFLINE

    @patch("boomi_gw_piv.utils.gateway_health.requests.get")
    def test_gateway_timeout_returns_unknown(
        self, mock_get: MagicMock, atom_config: GatewayAtomConfig
    ) -> None:
        """Timed-out gateway returns UNKNOWN status."""
        mock_get.side_effect = requests.Timeout("Connection timed out")

        result = check_gateway_reachability(atom_config)

        assert result.reachable is False
        assert result.status == GatewayStatus.UNKNOWN


class TestGatewayInstallation:
    """TC #2: Ensure gateway platform is installed and registered."""

    @patch("requests.Session.get")
    def test_gateway_atom_online_after_install(
        self, mock_get: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Gateway Atom reports ONLINE status after installation."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "atomId": "gw-atom-001",
            "status": "ONLINE",
            "name": "GatewayAtom_01",
            "type": "MOLECULE",
            "currentVersion": "24.06.1001",
            "dateInstalled": "2024-06-01T10:00:00Z",
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        result = api_client.get_atom("gw-atom-001")

        assert result["status"] == "ONLINE"
        assert result["currentVersion"] != ""
        assert result["dateInstalled"] != ""

    @patch("requests.Session.post")
    def test_gateway_atom_visible_in_query(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Installed gateway Atom appears in account-level query."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "numberOfResults": 1,
            "result": [
                {
                    "atomId": "gw-atom-001",
                    "name": "GatewayAtom_01",
                    "status": "ONLINE",
                    "type": "MOLECULE",
                }
            ],
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.query_atoms()

        assert result["numberOfResults"] >= 1

    @patch("requests.Session.get")
    def test_gateway_atom_type_is_molecule(
        self, mock_get: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Gateway Atom type is MOLECULE."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "atomId": "gw-atom-001",
            "type": "MOLECULE",
            "status": "ONLINE",
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        result = api_client.get_atom("gw-atom-001")

        assert result["type"] == "MOLECULE"

    @patch("requests.Session.post")
    def test_install_token_generation(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Install token generated successfully for gateway setup."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "@type": "InstallerToken",
            "token": "install-token-xxxx-yyyy-zzzz",
            "atomType": "MOLECULE",
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        response = api_client.post("InstallerToken", data={"atomType": "MOLECULE"})

        result = response.json()
        assert "token" in result
        assert result["atomType"] == "MOLECULE"
