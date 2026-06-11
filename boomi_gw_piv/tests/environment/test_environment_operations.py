"""PIV-ENV: Environment Migration and Update Tests.

TC #7: Environment Migration
TC #8: Environment Update
"""

from unittest.mock import MagicMock, patch

import pytest
import requests

from boomi_gw_piv.utils.gateway_client import GatewayAPIClient


class TestEnvironmentMigration:
    """TC #7: Ensure environment migration to gateway."""

    @patch("requests.Session.post")
    def test_migrate_environment_success(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Environment migration completes successfully."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "environmentId": "env-migrated-001",
            "status": "COMPLETE",
            "gatewayId": "gw-atom-001",
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.migrate_environment({
            "environmentId": "env-source-001",
            "targetGatewayId": "gw-atom-001",
        })

        assert result["status"] == "COMPLETE"
        assert result["gatewayId"] == "gw-atom-001"

    @patch("requests.Session.post")
    def test_migrate_sends_to_correct_endpoint(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Migration POST sent to EnvironmentMapExtensions."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"environmentId": "env-001"}
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        api_client.migrate_environment({"environmentId": "env-001"})

        call_url = mock_post.call_args[0][0]
        assert "EnvironmentMapExtensions" in call_url

    @patch("requests.Session.get")
    def test_environment_accessible_after_migration(
        self, mock_get: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Environment is accessible on gateway after migration."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "environmentId": "env-migrated-001",
            "name": "MigratedEnv",
            "classification": "PRODUCTION",
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        result = api_client.get_environment("env-migrated-001")

        assert result["environmentId"] == "env-migrated-001"

    @patch("requests.Session.post")
    def test_migrate_invalid_environment_returns_error(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Migrating non-existent environment returns 404."""
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_response.raise_for_status.side_effect = requests.HTTPError("404 Not Found")
        mock_post.return_value = mock_response

        with pytest.raises(requests.HTTPError, match="404"):
            api_client.migrate_environment({"environmentId": "nonexistent"})

    @patch("requests.Session.post")
    def test_generate_migration_token(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Migration token generated successfully."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "token": "migration-token-xxxx",
            "environmentId": "env-migrate",
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        response = api_client.post("MigrationToken", data={
            "environmentId": "env-migrate",
        })

        result = response.json()
        assert "token" in result


class TestEnvironmentUpdate:
    """TC #8: Ensure environment updates correctly."""

    @patch("requests.Session.post")
    def test_update_environment_config(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Environment configuration updated successfully."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "environmentId": "env-update-001",
            "name": "UpdatedEnv",
            "classification": "PRODUCTION",
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.update_environment("env-update-001", {
            "name": "UpdatedEnv",
        })

        assert result["name"] == "UpdatedEnv"

    @patch("requests.Session.post")
    def test_update_sends_to_correct_endpoint(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Update request sent to Environment/{envId}/update."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"environmentId": "env-001"}
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        api_client.update_environment("env-001", {"name": "X"})

        call_url = mock_post.call_args[0][0]
        assert "Environment/env-001/update" in call_url

    @patch("requests.Session.get")
    def test_verify_environment_after_update(
        self, mock_get: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """GET Environment confirms updated values."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "environmentId": "env-updated",
            "name": "NewName",
            "classification": "PRODUCTION",
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        result = api_client.get_environment("env-updated")

        assert result["name"] == "NewName"

    @patch("requests.Session.post")
    def test_generate_update_token(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Update token generated for environment update."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "token": "update-token-xxxx",
            "environmentId": "env-update",
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        response = api_client.post("UpdateToken", data={
            "environmentId": "env-update",
        })

        result = response.json()
        assert "token" in result

    @patch("requests.Session.post")
    def test_update_nonexistent_environment_returns_404(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Updating non-existent environment returns 404."""
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_response.raise_for_status.side_effect = requests.HTTPError("404 Not Found")
        mock_post.return_value = mock_response

        with pytest.raises(requests.HTTPError, match="404"):
            api_client.update_environment("nonexistent", {"name": "X"})
