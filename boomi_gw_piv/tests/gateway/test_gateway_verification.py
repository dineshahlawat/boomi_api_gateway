"""PIV-GW: Gateway Verification and Health Monitoring Tests.

TC #6: Gateway Verification
TC #25: Gateway Health Monitoring
"""

from unittest.mock import MagicMock, patch

import pytest
import requests

from boomi_gw_piv.config.settings import GatewayAtomConfig
from boomi_gw_piv.utils.gateway_client import GatewayAPIClient
from boomi_gw_piv.utils.gateway_health import (
    GatewayHealthResult,
    GatewayStatus,
    check_gateway_reachability,
    parse_gateway_status,
)
from boomi_gw_piv.utils.validators import validate_gateway_health_response


class TestGatewayVerification:
    """TC #6: Ensure gateway health and readiness."""

    @patch("requests.Session.get")
    def test_gateway_atom_online(
        self, mock_get: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Gateway Atom is ONLINE."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "atomId": "gw-atom-001",
            "status": "ONLINE",
            "type": "MOLECULE",
            "currentVersion": "24.06.1001",
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        result = api_client.get_atom("gw-atom-001")

        assert result["status"] == "ONLINE"

    @patch("requests.Session.post")
    def test_gateway_api_components_deployed(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """API components are deployed on the gateway."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "numberOfResults": 5,
            "result": [
                {"componentId": f"api-comp-{i}", "status": "ACTIVE"}
                for i in range(5)
            ],
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.query_api_components()

        assert result["numberOfResults"] > 0
        assert all(c["status"] == "ACTIVE" for c in result["result"])

    @patch("boomi_gw_piv.utils.gateway_health.requests.get")
    def test_gateway_health_endpoint_responsive(
        self, mock_get: MagicMock, atom_config: GatewayAtomConfig
    ) -> None:
        """Gateway health endpoint is responsive."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"status": "healthy", "version": "24.06"}
        mock_get.return_value = mock_response

        result = check_gateway_reachability(atom_config)

        assert result.status == GatewayStatus.ONLINE
        assert result.reachable is True

    def test_validate_health_response_online(self) -> None:
        """ONLINE health response validates successfully."""
        response = {
            "status": "ONLINE",
            "currentVersion": "24.06.1001",
            "atomId": "gw-001",
        }
        issues = validate_gateway_health_response(response)

        assert len(issues) == 0

    def test_validate_health_response_offline(self) -> None:
        """OFFLINE health response reports issues."""
        response = {"status": "OFFLINE", "currentVersion": "24.06.1001"}
        issues = validate_gateway_health_response(response)

        assert len(issues) > 0
        assert any("not ONLINE" in i for i in issues)

    def test_validate_health_response_missing_version(self) -> None:
        """Missing version in health response reports issue."""
        response = {"status": "ONLINE"}
        issues = validate_gateway_health_response(response)

        assert any("currentVersion" in i for i in issues)


class TestGatewayStatusParsing:
    """Gateway status parsing."""

    def test_parse_online_status(self) -> None:
        assert parse_gateway_status({"status": "ONLINE"}) == GatewayStatus.ONLINE

    def test_parse_offline_status(self) -> None:
        assert parse_gateway_status({"status": "OFFLINE"}) == GatewayStatus.OFFLINE

    def test_parse_paused_status(self) -> None:
        assert parse_gateway_status({"status": "PAUSED"}) == GatewayStatus.PAUSED

    def test_parse_stopped_status(self) -> None:
        assert parse_gateway_status({"status": "STOPPED"}) == GatewayStatus.STOPPED

    def test_parse_deleted_status(self) -> None:
        assert parse_gateway_status({"status": "DELETED"}) == GatewayStatus.DELETED

    def test_parse_lowercase_status(self) -> None:
        assert parse_gateway_status({"status": "online"}) == GatewayStatus.ONLINE

    def test_parse_unknown_status(self) -> None:
        assert parse_gateway_status({"status": "MAINTENANCE"}) == GatewayStatus.UNKNOWN

    def test_parse_empty_status(self) -> None:
        assert parse_gateway_status({"status": ""}) == GatewayStatus.UNKNOWN

    def test_parse_missing_status(self) -> None:
        assert parse_gateway_status({}) == GatewayStatus.UNKNOWN


class TestGatewayHealthMonitoring:
    """TC #25: Ensure monitoring is active."""

    @patch("requests.Session.get")
    def test_all_nodes_online(
        self, mock_get: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """All gateway nodes report ONLINE."""
        responses = [MagicMock() for _ in range(3)]
        for i, r in enumerate(responses):
            r.status_code = 200
            r.json.return_value = {
                "atomId": f"gw-node-{i}",
                "status": "ONLINE",
            }
            r.raise_for_status.return_value = None
        mock_get.side_effect = responses

        for i in range(3):
            result = api_client.get_atom(f"gw-node-{i}")
            assert result["status"] == "ONLINE"

    @patch("requests.Session.post")
    def test_deployed_apis_active(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """All deployed APIs are active."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "numberOfResults": 3,
            "result": [
                {"componentId": f"api-{i}", "status": "ACTIVE"} for i in range(3)
            ],
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.query_api_components()

        assert all(c["status"] == "ACTIVE" for c in result["result"])

    @patch("boomi_gw_piv.utils.gateway_health.requests.get")
    def test_health_check_returns_version(
        self, mock_get: MagicMock, atom_config: GatewayAtomConfig
    ) -> None:
        """Health check returns gateway version."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"status": "ok", "version": "24.06.1001"}
        mock_get.return_value = mock_response

        result = check_gateway_reachability(atom_config)

        assert result.version == "24.06.1001"

    def test_health_result_attributes(self) -> None:
        """GatewayHealthResult stores all attributes."""
        result = GatewayHealthResult(
            status=GatewayStatus.ONLINE,
            reachable=True,
            version="24.06.1001",
            api_count=5,
        )

        assert result.status == GatewayStatus.ONLINE
        assert result.reachable is True
        assert result.version == "24.06.1001"
        assert result.api_count == 5
        assert result.error is None
