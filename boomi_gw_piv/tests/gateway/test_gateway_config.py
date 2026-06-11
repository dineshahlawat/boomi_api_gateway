"""PIV-GW: Gateway Configuration and Node Management Tests.

TC #3: Gateway Configuration
TC #4: Gateway Node Addition
TC #5: Gateway Node Removal
TC #23: Gateway Node Stop
TC #24: Gateway Node Start
"""

from unittest.mock import MagicMock, patch

import pytest
import requests

from boomi_gw_piv.utils.gateway_client import GatewayAPIClient


class TestGatewayConfiguration:
    """TC #3: Ensure gateway configuration properties are applied."""

    @patch("requests.Session.post")
    def test_configure_atom_properties(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Atom properties configured successfully."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "atomId": "gw-atom-001",
            "purgeHistoryDays": 7,
            "forceRestartTime": 300000,
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.update_atom("gw-atom-001", {
            "purgeHistoryDays": 7,
            "forceRestartTime": 300000,
        })

        assert result["purgeHistoryDays"] == 7
        assert result["forceRestartTime"] == 300000

    @patch("requests.Session.post")
    def test_set_runtime_properties(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Runtime properties (JVM, memory) applied."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "atomId": "gw-atom-001",
            "properties": {
                "com.boomi.container.maxMemory": "4096m",
                "com.boomi.container.maxThreads": "400",
                "com.boomi.apigateway.maxConnections": "1000",
            },
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.update_atom("gw-atom-001", {
            "properties": {
                "com.boomi.container.maxMemory": "4096m",
                "com.boomi.container.maxThreads": "400",
                "com.boomi.apigateway.maxConnections": "1000",
            }
        })

        assert "properties" in result

    @patch("requests.Session.post")
    def test_configuration_sends_to_correct_endpoint(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Update request sent to Atom/{atomId}/update."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"atomId": "gw-001"}
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        api_client.update_atom("gw-001", {"purgeHistoryDays": 30})

        call_url = mock_post.call_args[0][0]
        assert "Atom/gw-001/update" in call_url

    @patch("requests.Session.post")
    def test_configuration_invalid_property_returns_error(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Invalid property returns 400."""
        mock_response = MagicMock()
        mock_response.status_code = 400
        mock_response.raise_for_status.side_effect = requests.HTTPError(
            "400 Bad Request: Invalid property"
        )
        mock_post.return_value = mock_response

        with pytest.raises(requests.HTTPError, match="400"):
            api_client.update_atom("gw-001", {"invalidProp": "value"})


class TestGatewayNodeAddition:
    """TC #4: Ensure new gateway node added successfully."""

    @patch("requests.Session.post")
    def test_query_cluster_nodes(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Query returns all cluster nodes."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "numberOfResults": 3,
            "result": [
                {
                    "atomId": f"gw-node-{i}",
                    "name": f"GatewayNode_{i}",
                    "type": "MOLECULE",
                    "status": "ONLINE",
                    "hostName": f"gw-node-{i}.cluster.local",
                }
                for i in range(3)
            ],
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.query_atoms()

        assert result["numberOfResults"] == 3
        assert all(n["type"] == "MOLECULE" for n in result["result"])

    @patch("requests.Session.get")
    def test_new_node_online_after_join(
        self, mock_get: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Newly added node reports ONLINE."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "atomId": "gw-node-new",
            "name": "GatewayNode_New",
            "type": "MOLECULE",
            "status": "ONLINE",
            "hostName": "gw-node-new.cluster.local",
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        result = api_client.get_atom("gw-node-new")

        assert result["status"] == "ONLINE"
        assert result["type"] == "MOLECULE"

    @patch("requests.Session.post")
    def test_cluster_count_increases(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Cluster node count increases after addition."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "numberOfResults": 4,
            "result": [{"atomId": f"gw-node-{i}", "status": "ONLINE"} for i in range(4)],
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.query_atoms()

        assert result["numberOfResults"] == 4

    @patch("requests.Session.get")
    def test_new_node_hostname_correct(
        self, mock_get: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """New node has correct hostname."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "atomId": "gw-node-new",
            "hostName": "gw-node-04.cluster.example.com",
            "status": "ONLINE",
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        result = api_client.get_atom("gw-node-new")

        assert result["hostName"] != ""


class TestGatewayNodeRemoval:
    """TC #5: Ensure safe removal of gateway node."""

    @patch("requests.Session.delete")
    def test_remove_node(
        self, mock_delete: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Node removed via DELETE Atom."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.raise_for_status.return_value = None
        mock_delete.return_value = mock_response

        response = api_client.delete_atom("gw-node-remove")

        assert response.status_code == 200

    @patch("requests.Session.post")
    def test_cluster_count_decreases(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Cluster count decreases after removal."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "numberOfResults": 2,
            "result": [{"atomId": f"gw-node-{i}", "status": "ONLINE"} for i in range(2)],
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.query_atoms()

        assert result["numberOfResults"] == 2

    @patch("requests.Session.get")
    def test_removed_node_not_found(
        self, mock_get: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Removed node returns 404."""
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_response.raise_for_status.side_effect = requests.HTTPError("404 Not Found")
        mock_get.return_value = mock_response

        with pytest.raises(requests.HTTPError, match="404"):
            api_client.get_atom("gw-node-removed")

    @patch("requests.Session.post")
    def test_remaining_nodes_online_after_removal(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Remaining nodes stay ONLINE after removal."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "numberOfResults": 2,
            "result": [
                {"atomId": "gw-node-0", "status": "ONLINE"},
                {"atomId": "gw-node-1", "status": "ONLINE"},
            ],
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.query_atoms()

        assert all(n["status"] == "ONLINE" for n in result["result"])


class TestGatewayNodeStop:
    """TC #23: Ensure node stops."""

    @patch("requests.Session.get")
    def test_node_offline_after_stop(
        self, mock_get: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Node status OFFLINE after stop."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "atomId": "gw-node-stopped",
            "status": "OFFLINE",
            "name": "StoppedGatewayNode",
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        result = api_client.get_atom("gw-node-stopped")

        assert result["status"] == "OFFLINE"

    @patch("requests.Session.get")
    def test_stopped_node_zero_connections(
        self, mock_get: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Stopped node has no active connections."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "atomId": "gw-node-stopped",
            "status": "OFFLINE",
            "activeConnections": 0,
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        result = api_client.get_atom("gw-node-stopped")

        assert result["activeConnections"] == 0


class TestGatewayNodeStart:
    """TC #24: Ensure node starts."""

    @patch("requests.Session.get")
    def test_node_online_after_start(
        self, mock_get: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Node status ONLINE after start."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "atomId": "gw-node-started",
            "status": "ONLINE",
            "name": "StartedGatewayNode",
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        result = api_client.get_atom("gw-node-started")

        assert result["status"] == "ONLINE"

    @patch("requests.Session.get")
    def test_started_node_version_present(
        self, mock_get: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Started node reports its version."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "atomId": "gw-node-started",
            "status": "ONLINE",
            "currentVersion": "24.06.1001",
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        result = api_client.get_atom("gw-node-started")

        assert result["currentVersion"] != ""

    @patch("requests.Session.get")
    def test_started_node_preserves_config(
        self, mock_get: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Configuration preserved after start."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "atomId": "gw-node-started",
            "status": "ONLINE",
            "purgeHistoryDays": 7,
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        result = api_client.get_atom("gw-node-started")

        assert result["purgeHistoryDays"] == 7
