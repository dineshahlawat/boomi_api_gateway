"""PIV-PLAN: Plan CRUD Tests.

TC #17: Plan Creation
TC #18: Plan Update
TC #19: Plan Deletion
"""

from unittest.mock import MagicMock, patch

import pytest
import requests

from boomi_gw_piv.utils.gateway_client import GatewayAPIClient
from boomi_gw_piv.utils.validators import validate_plan_response


class TestPlanCreation:
    """TC #17: Ensure plan created."""

    @patch("requests.Session.post")
    def test_create_plan(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Plan created with valid ID."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "@type": "ApiPlan",
            "planId": "plan-001",
            "name": "Gold_Plan",
            "rateLimit": 1000,
            "quotaLimit": 10000,
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.create_plan({
            "name": "Gold_Plan",
            "rateLimit": 1000,
            "quotaLimit": 10000,
        })

        assert result["planId"] == "plan-001"
        assert result["name"] == "Gold_Plan"

    @patch("requests.Session.post")
    def test_create_sends_to_correct_endpoint(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """POST sent to ApiPlan."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"planId": "plan-001"}
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        api_client.create_plan({"name": "Test"})

        call_url = mock_post.call_args[0][0]
        assert call_url.endswith("/ApiPlan")

    @patch("requests.Session.post")
    def test_store_plan_id(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Plan ID captured from response."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "planId": "plan-stored-001",
            "name": "StoredPlan",
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.create_plan({"name": "StoredPlan"})

        assert result["planId"] == "plan-stored-001"

    @patch("requests.Session.post")
    def test_generate_plan_token(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Token generated for plan creation."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"token": "plan-token-xxxx"}
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        response = api_client.post("PlanToken", data={})

        result = response.json()
        assert "token" in result

    def test_validate_plan_response_success(self) -> None:
        """Valid plan response passes validation."""
        response = {"planId": "p-001", "name": "GoldPlan"}
        issues = validate_plan_response(response)

        assert len(issues) == 0

    def test_validate_plan_response_missing_id(self) -> None:
        """Missing planId detected."""
        response = {"name": "TestPlan"}
        issues = validate_plan_response(response)

        assert any("planId" in i for i in issues)

    @patch("requests.Session.post")
    def test_create_duplicate_plan_returns_error(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Duplicate plan name returns error."""
        mock_response = MagicMock()
        mock_response.status_code = 400
        mock_response.raise_for_status.side_effect = requests.HTTPError("400 Bad Request")
        mock_post.return_value = mock_response

        with pytest.raises(requests.HTTPError, match="400"):
            api_client.create_plan({"name": "Existing_Plan"})


class TestPlanUpdate:
    """TC #18: Ensure plan updated."""

    @patch("requests.Session.post")
    def test_update_plan_rate_limit(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Plan rate limit updated."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "planId": "plan-update-001",
            "name": "Gold_Plan",
            "rateLimit": 2000,
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.update_plan("plan-update-001", {"rateLimit": 2000})

        assert result["rateLimit"] == 2000

    @patch("requests.Session.post")
    def test_update_sends_to_correct_endpoint(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Update sent to ApiPlan/{planId}/update."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"planId": "plan-001"}
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        api_client.update_plan("plan-001", {"rateLimit": 500})

        call_url = mock_post.call_args[0][0]
        assert "ApiPlan/plan-001/update" in call_url

    @patch("requests.Session.post")
    def test_query_plan_before_update(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Plan can be queried before update."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "numberOfResults": 1,
            "result": [{"planId": "plan-001", "name": "Gold_Plan", "rateLimit": 1000}],
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.query_plans()

        assert result["numberOfResults"] == 1

    @patch("requests.Session.post")
    def test_update_nonexistent_plan_returns_404(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Updating non-existent plan returns 404."""
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_response.raise_for_status.side_effect = requests.HTTPError("404 Not Found")
        mock_post.return_value = mock_response

        with pytest.raises(requests.HTTPError, match="404"):
            api_client.update_plan("nonexistent", {"rateLimit": 500})


class TestPlanDeletion:
    """TC #19: Ensure safe plan removal."""

    @patch("requests.Session.delete")
    def test_delete_plan(
        self, mock_delete: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Plan deleted successfully."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.raise_for_status.return_value = None
        mock_delete.return_value = mock_response

        response = api_client.delete_plan("plan-to-delete")

        assert response.status_code == 200

    @patch("requests.Session.delete")
    def test_delete_sends_to_correct_endpoint(
        self, mock_delete: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """DELETE sent to ApiPlan/{planId}."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.raise_for_status.return_value = None
        mock_delete.return_value = mock_response

        api_client.delete_plan("plan-del-001")

        call_url = mock_delete.call_args[0][0]
        assert "ApiPlan/plan-del-001" in call_url

    @patch("requests.Session.delete")
    def test_delete_plan_with_dependencies_returns_409(
        self, mock_delete: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Deleting plan with active subscriptions returns 409."""
        mock_response = MagicMock()
        mock_response.status_code = 409
        mock_response.raise_for_status.side_effect = requests.HTTPError(
            "409 Conflict: Plan has active subscriptions"
        )
        mock_delete.return_value = mock_response

        with pytest.raises(requests.HTTPError, match="409"):
            api_client.delete_plan("plan-with-subs")

    @patch("requests.Session.post")
    def test_verify_plan_removed(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Plan not in query results after deletion."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"numberOfResults": 0, "result": []}
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.query_plans()

        assert result["numberOfResults"] == 0

    @patch("requests.Session.delete")
    def test_delete_nonexistent_plan_returns_404(
        self, mock_delete: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Deleting non-existent plan returns 404."""
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_response.raise_for_status.side_effect = requests.HTTPError("404 Not Found")
        mock_delete.return_value = mock_response

        with pytest.raises(requests.HTTPError, match="404"):
            api_client.delete_plan("nonexistent")
