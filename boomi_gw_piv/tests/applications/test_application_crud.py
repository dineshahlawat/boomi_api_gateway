"""PIV-APP: Application Creation and Deletion Tests.

TC #15: Application Creation
TC #16: Application Deletion
"""

from unittest.mock import MagicMock, patch

import pytest
import requests

from boomi_gw_piv.utils.gateway_client import GatewayAPIClient
from boomi_gw_piv.utils.validators import validate_application_response


class TestApplicationCreation:
    """TC #15: Ensure app created."""

    @patch("requests.Session.post")
    def test_create_application(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Application created with valid ID."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "@type": "ApiApplication",
            "applicationId": "app-001",
            "name": "OrderService_App",
            "apiKey": "ak-xxxx-yyyy-zzzz",
            "status": "ACTIVE",
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.create_application({
            "name": "OrderService_App",
        })

        assert result["applicationId"] == "app-001"
        assert "apiKey" in result

    @patch("requests.Session.post")
    def test_create_sends_to_correct_endpoint(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """POST sent to ApiApplication."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"applicationId": "app-001"}
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        api_client.create_application({"name": "Test"})

        call_url = mock_post.call_args[0][0]
        assert call_url.endswith("/ApiApplication")

    @patch("requests.Session.post")
    def test_capture_application_id(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Application ID captured from response."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "applicationId": "app-captured-001",
            "name": "CapturedApp",
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.create_application({"name": "CapturedApp"})

        assert result["applicationId"] == "app-captured-001"

    @patch("requests.Session.post")
    def test_generate_app_token(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Application token generated during creation."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "applicationId": "app-tok-001",
            "name": "TokenApp",
            "apiKey": "ak-generated-key",
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.create_application({"name": "TokenApp"})

        assert result["apiKey"] != ""

    def test_validate_application_response_success(self) -> None:
        """Valid application response passes validation."""
        response = {"applicationId": "app-001", "name": "TestApp"}
        issues = validate_application_response(response)

        assert len(issues) == 0

    def test_validate_application_response_missing_id(self) -> None:
        """Missing applicationId detected."""
        response = {"name": "TestApp"}
        issues = validate_application_response(response)

        assert any("applicationId" in i for i in issues)

    @patch("requests.Session.post")
    def test_create_duplicate_app_returns_error(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Duplicate application name returns error."""
        mock_response = MagicMock()
        mock_response.status_code = 400
        mock_response.raise_for_status.side_effect = requests.HTTPError("400 Bad Request")
        mock_post.return_value = mock_response

        with pytest.raises(requests.HTTPError, match="400"):
            api_client.create_application({"name": "Existing_App"})


class TestApplicationDeletion:
    """TC #16: Ensure app deleted."""

    @patch("requests.Session.delete")
    def test_delete_application(
        self, mock_delete: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Application deleted successfully."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.raise_for_status.return_value = None
        mock_delete.return_value = mock_response

        response = api_client.delete_application("app-to-delete")

        assert response.status_code == 200

    @patch("requests.Session.delete")
    def test_delete_sends_to_correct_endpoint(
        self, mock_delete: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """DELETE sent to ApiApplication/{appId}."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.raise_for_status.return_value = None
        mock_delete.return_value = mock_response

        api_client.delete_application("app-del-001")

        call_url = mock_delete.call_args[0][0]
        assert "ApiApplication/app-del-001" in call_url

    @patch("requests.Session.post")
    def test_verify_app_removed_after_deletion(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Application not in query results after deletion."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"numberOfResults": 0, "result": []}
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.query_applications()

        assert result["numberOfResults"] == 0

    @patch("requests.Session.delete")
    def test_delete_app_with_subscriptions_first(
        self, mock_delete: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Deleting app with active subscriptions returns 409."""
        mock_response = MagicMock()
        mock_response.status_code = 409
        mock_response.raise_for_status.side_effect = requests.HTTPError(
            "409 Conflict: Application has active subscriptions"
        )
        mock_delete.return_value = mock_response

        with pytest.raises(requests.HTTPError, match="409"):
            api_client.delete_application("app-with-subs")

    @patch("requests.Session.delete")
    def test_delete_nonexistent_app_returns_404(
        self, mock_delete: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Deleting non-existent app returns 404."""
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_response.raise_for_status.side_effect = requests.HTTPError("404 Not Found")
        mock_delete.return_value = mock_response

        with pytest.raises(requests.HTTPError, match="404"):
            api_client.delete_application("nonexistent")
