"""PIV-API: API Deployment, Undeployment, and Verification Tests.

TC #12: API Deployment
TC #13: API Undeployment
TC #14: API Verification
"""

from unittest.mock import MagicMock, patch

import pytest
import requests

from boomi_gw_piv.utils.gateway_client import GatewayAPIClient
from boomi_gw_piv.utils.validators import validate_deployment_response


class TestAPIDeployment:
    """TC #12: Ensure APIs deployed."""

    @patch("requests.Session.post")
    def test_deploy_api_package(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """API package deployed successfully."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "@type": "DeployedPackage",
            "deploymentId": "deploy-api-001",
            "packageId": "pkg-api-001",
            "environmentId": "env-gw-001",
            "componentId": "comp-api-001",
            "active": True,
            "current": True,
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.deploy_package({
            "packageId": "pkg-api-001",
            "environmentId": "env-gw-001",
        })

        assert result["deploymentId"] == "deploy-api-001"
        assert result["active"] is True

    @patch("requests.Session.post")
    def test_deploy_sends_to_correct_endpoint(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """POST sent to DeployedPackage."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"deploymentId": "d-001"}
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        api_client.deploy_package({"packageId": "p", "environmentId": "e"})

        call_url = mock_post.call_args[0][0]
        assert call_url.endswith("/DeployedPackage")

    @patch("requests.Session.post")
    def test_deploy_with_policy_attachment(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """API deployed with policy attached."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "deploymentId": "deploy-with-policy",
            "packageId": "pkg-api-002",
            "environmentId": "env-gw-001",
            "componentId": "comp-api-002",
            "policyRules": ["rule-rate-limit", "rule-auth"],
            "active": True,
            "current": True,
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.deploy_package({
            "packageId": "pkg-api-002",
            "environmentId": "env-gw-001",
        })

        assert "policyRules" in result
        assert len(result["policyRules"]) == 2

    def test_validate_deployment_response_success(self) -> None:
        """Valid deployment response passes validation."""
        response = {
            "deploymentId": "d-001",
            "packageId": "p-001",
            "environmentId": "e-001",
            "componentId": "c-001",
        }
        issues = validate_deployment_response(response)

        assert len(issues) == 0

    def test_validate_deployment_response_missing_fields(self) -> None:
        """Missing fields detected in deployment response."""
        response = {"deploymentId": "d-001"}
        issues = validate_deployment_response(response)

        assert len(issues) > 0

    @patch("requests.Session.post")
    def test_generate_deployment_token(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Deployment token generated before API deploy."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "token": "deploy-token-xxxx",
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        response = api_client.post("DeploymentToken", data={})

        result = response.json()
        assert "token" in result

    @patch("requests.Session.post")
    def test_deploy_to_invalid_environment_returns_error(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Deploy to non-existent environment returns 404."""
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_response.raise_for_status.side_effect = requests.HTTPError("404 Not Found")
        mock_post.return_value = mock_response

        with pytest.raises(requests.HTTPError, match="404"):
            api_client.deploy_package({
                "packageId": "p", "environmentId": "nonexistent"
            })


class TestAPIUndeployment:
    """TC #13: Ensure APIs removed."""

    @patch("requests.Session.delete")
    def test_undeploy_api_success(
        self, mock_delete: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """API undeployed successfully."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.raise_for_status.return_value = None
        mock_delete.return_value = mock_response

        response = api_client.undeploy_package("deploy-api-remove")

        assert response.status_code == 200

    @patch("requests.Session.delete")
    def test_undeploy_sends_to_correct_endpoint(
        self, mock_delete: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """DELETE sent to DeployedPackage/{deploymentId}."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.raise_for_status.return_value = None
        mock_delete.return_value = mock_response

        api_client.undeploy_package("deploy-del-001")

        call_url = mock_delete.call_args[0][0]
        assert "DeployedPackage/deploy-del-001" in call_url

    @patch("requests.Session.post")
    def test_verify_api_removed_after_undeploy(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Query returns empty after undeploy."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"numberOfResults": 0, "result": []}
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.query_deployed_packages()

        assert result["numberOfResults"] == 0

    @patch("requests.Session.delete")
    def test_undeploy_nonexistent_returns_404(
        self, mock_delete: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Undeploy non-existent package returns 404."""
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_response.raise_for_status.side_effect = requests.HTTPError("404 Not Found")
        mock_delete.return_value = mock_response

        with pytest.raises(requests.HTTPError, match="404"):
            api_client.undeploy_package("nonexistent")


class TestAPIVerification:
    """TC #14: Ensure API active."""

    @patch("requests.Session.post")
    def test_query_deployed_apis_active(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Deployed APIs are active."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "numberOfResults": 3,
            "result": [
                {"deploymentId": f"d-{i}", "active": True, "current": True}
                for i in range(3)
            ],
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.query_deployed_packages()

        assert all(d["active"] for d in result["result"])
        assert all(d["current"] for d in result["result"])

    @patch("requests.Session.post")
    def test_query_api_components_status(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """API components report ACTIVE status."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "numberOfResults": 2,
            "result": [
                {"componentId": "api-comp-1", "status": "ACTIVE", "name": "OrderAPI"},
                {"componentId": "api-comp-2", "status": "ACTIVE", "name": "UserAPI"},
            ],
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.query_api_components()

        assert all(c["status"] == "ACTIVE" for c in result["result"])

    @patch("requests.Session.post")
    def test_api_has_valid_deployment_id(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Each deployed API has a non-empty deploymentId."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "numberOfResults": 2,
            "result": [
                {"deploymentId": "deploy-001", "active": True},
                {"deploymentId": "deploy-002", "active": True},
            ],
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.query_deployed_packages()

        for d in result["result"]:
            assert d["deploymentId"] != ""
