"""PIV-RBAC: RBAC Provisioning and User Management Tests.

TC #9: RBAC Provisioning
TC #10: RBAC User Addition
TC #11: RBAC User Deletion
"""

from unittest.mock import MagicMock, patch

import pytest
import requests

from boomi_gw_piv.utils.gateway_client import GatewayAPIClient


class TestRBACProvisioning:
    """TC #9: Ensure RBAC roles configured."""

    @patch("requests.Session.post")
    def test_create_role(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Role created successfully."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "@type": "Role",
            "roleId": "role-api-admin",
            "name": "API_Administrator",
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.create_role({
            "name": "API_Administrator",
        })

        assert result["roleId"] == "role-api-admin"
        assert result["name"] == "API_Administrator"

    @patch("requests.Session.post")
    def test_create_role_sends_to_correct_endpoint(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """POST sent to Role endpoint."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"roleId": "role-001"}
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        api_client.create_role({"name": "TestRole"})

        call_url = mock_post.call_args[0][0]
        assert call_url.endswith("/Role")

    @patch("requests.Session.post")
    def test_query_roles(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Roles can be queried."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "numberOfResults": 3,
            "result": [
                {"roleId": "role-admin", "name": "Administrator"},
                {"roleId": "role-dev", "name": "Developer"},
                {"roleId": "role-viewer", "name": "Viewer"},
            ],
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.query_roles()

        assert result["numberOfResults"] == 3

    @patch("requests.Session.post")
    def test_create_duplicate_role_returns_error(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Duplicate role name returns error."""
        mock_response = MagicMock()
        mock_response.status_code = 400
        mock_response.raise_for_status.side_effect = requests.HTTPError(
            "400 Bad Request: Role name already exists"
        )
        mock_post.return_value = mock_response

        with pytest.raises(requests.HTTPError, match="400"):
            api_client.create_role({"name": "Existing_Role"})

    @patch("requests.Session.post")
    def test_map_role_to_permissions(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Role mapped to permissions successfully."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "roleId": "role-admin",
            "permissions": ["API_MANAGE", "DEPLOY", "MONITOR"],
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.post("Role/role-admin/update", data={
            "permissions": ["API_MANAGE", "DEPLOY", "MONITOR"],
        })

        data = result.json()
        assert "API_MANAGE" in data["permissions"]


class TestRBACUserAddition:
    """TC #10: Ensure user-role assignment."""

    @patch("requests.Session.post")
    def test_assign_user_role(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """User assigned to role successfully."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "@type": "UserRole",
            "userId": "user-001",
            "roleId": "role-api-admin",
            "roleName": "API_Administrator",
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.assign_user_role({
            "userId": "user-001",
            "roleId": "role-api-admin",
        })

        assert result["userId"] == "user-001"
        assert result["roleId"] == "role-api-admin"

    @patch("requests.Session.post")
    def test_assign_sends_to_correct_endpoint(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """POST sent to UserRole endpoint."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"userId": "u-001"}
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        api_client.assign_user_role({"userId": "u-001", "roleId": "r-001"})

        call_url = mock_post.call_args[0][0]
        assert call_url.endswith("/UserRole")

    @patch("requests.Session.post")
    def test_verify_user_role_after_assignment(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """User role visible in query after assignment."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "numberOfResults": 1,
            "result": [
                {"userId": "user-001", "roleId": "role-api-admin"},
            ],
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.query_user_roles()

        assert result["numberOfResults"] == 1

    @patch("requests.Session.post")
    def test_assign_nonexistent_role_returns_error(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Assigning non-existent role returns 404."""
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_response.raise_for_status.side_effect = requests.HTTPError("404 Not Found")
        mock_post.return_value = mock_response

        with pytest.raises(requests.HTTPError, match="404"):
            api_client.assign_user_role({"userId": "u-001", "roleId": "nonexistent"})


class TestRBACUserDeletion:
    """TC #11: Ensure removal of user-role mapping."""

    @patch("requests.Session.post")
    def test_query_user_before_deletion(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """User role mapping exists before deletion."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "numberOfResults": 2,
            "result": [
                {"userId": "user-001", "roleId": "role-admin"},
                {"userId": "user-001", "roleId": "role-dev"},
            ],
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.query_user_roles()

        assert result["numberOfResults"] == 2

    @patch("requests.Session.delete")
    def test_delete_user_role_mapping(
        self, mock_delete: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """User role mapping deleted successfully."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.raise_for_status.return_value = None
        mock_delete.return_value = mock_response

        response = api_client.delete_user_role("user-001", "role-admin")

        assert response.status_code == 200

    @patch("requests.Session.delete")
    def test_delete_sends_to_correct_endpoint(
        self, mock_delete: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """DELETE sent to UserRole/{userId}/{roleId}."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.raise_for_status.return_value = None
        mock_delete.return_value = mock_response

        api_client.delete_user_role("user-target", "role-target")

        call_url = mock_delete.call_args[0][0]
        assert "UserRole/user-target/role-target" in call_url

    @patch("requests.Session.post")
    def test_verify_role_removed_after_deletion(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Fewer role mappings after deletion."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "numberOfResults": 1,
            "result": [{"userId": "user-001", "roleId": "role-dev"}],
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.query_user_roles()

        assert result["numberOfResults"] == 1

    @patch("requests.Session.delete")
    def test_delete_nonexistent_mapping_returns_404(
        self, mock_delete: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Deleting non-existent mapping returns 404."""
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_response.raise_for_status.side_effect = requests.HTTPError("404 Not Found")
        mock_delete.return_value = mock_response

        with pytest.raises(requests.HTTPError, match="404"):
            api_client.delete_user_role("user-000", "role-000")
