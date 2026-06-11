"""PIV-RULE: Policy Rule CRUD Tests.

TC #20: Policy Rule Creation
TC #21: Policy Rule Update
TC #22: Policy Rule Deletion
"""

from unittest.mock import MagicMock, patch

import pytest
import requests

from boomi_gw_piv.utils.gateway_client import GatewayAPIClient
from boomi_gw_piv.utils.validators import validate_policy_type


class TestPolicyRuleCreation:
    """TC #20: Ensure rule creation."""

    @patch("requests.Session.post")
    def test_create_rate_limit_rule(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Rate limit rule created with valid ID."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "@type": "ApiPolicyRule",
            "ruleId": "rule-rl-001",
            "name": "RateLimit_1000",
            "type": "RATE_LIMIT",
            "limit": 1000,
            "interval": "MINUTE",
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.create_policy_rule({
            "name": "RateLimit_1000",
            "type": "RATE_LIMIT",
            "limit": 1000,
            "interval": "MINUTE",
        })

        assert result["ruleId"] == "rule-rl-001"
        assert result["type"] == "RATE_LIMIT"

    @patch("requests.Session.post")
    def test_create_ip_filter_rule(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """IP filter rule created."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "ruleId": "rule-ip-001",
            "name": "IPFilter_Whitelist",
            "type": "IP_FILTER",
            "allowedIPs": ["10.0.0.0/8", "172.16.0.0/12"],
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.create_policy_rule({
            "name": "IPFilter_Whitelist",
            "type": "IP_FILTER",
            "allowedIPs": ["10.0.0.0/8"],
        })

        assert result["type"] == "IP_FILTER"

    @patch("requests.Session.post")
    def test_create_auth_rule(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Authentication rule created."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "ruleId": "rule-auth-001",
            "name": "OAuth2_Auth",
            "type": "AUTHENTICATION",
            "authType": "OAuth2",
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.create_policy_rule({
            "name": "OAuth2_Auth",
            "type": "AUTHENTICATION",
        })

        assert result["type"] == "AUTHENTICATION"

    @patch("requests.Session.post")
    def test_create_sends_to_correct_endpoint(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """POST sent to ApiPolicyRule."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"ruleId": "rule-001"}
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        api_client.create_policy_rule({"name": "Test", "type": "RATE_LIMIT"})

        call_url = mock_post.call_args[0][0]
        assert call_url.endswith("/ApiPolicyRule")

    @patch("requests.Session.post")
    def test_store_rule_id(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Rule ID captured from response."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "ruleId": "rule-captured-001",
            "name": "CapturedRule",
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.create_policy_rule({"name": "CapturedRule"})

        assert result["ruleId"] == "rule-captured-001"

    def test_validate_rate_limit_type(self) -> None:
        assert validate_policy_type("RATE_LIMIT") is True

    def test_validate_ip_filter_type(self) -> None:
        assert validate_policy_type("IP_FILTER") is True

    def test_validate_auth_type(self) -> None:
        assert validate_policy_type("AUTHENTICATION") is True

    def test_validate_cors_type(self) -> None:
        assert validate_policy_type("CORS") is True

    def test_validate_quota_type(self) -> None:
        assert validate_policy_type("QUOTA") is True

    def test_validate_custom_type(self) -> None:
        assert validate_policy_type("CUSTOM") is True

    def test_validate_invalid_type(self) -> None:
        assert validate_policy_type("INVALID") is False

    def test_validate_empty_type(self) -> None:
        assert validate_policy_type("") is False


class TestPolicyRuleUpdate:
    """TC #21: Ensure rule update."""

    @patch("requests.Session.post")
    def test_update_rule_limit(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Rule rate limit updated."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "ruleId": "rule-upd-001",
            "name": "RateLimit_Updated",
            "limit": 2000,
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.update_policy_rule("rule-upd-001", {"limit": 2000})

        assert result["limit"] == 2000

    @patch("requests.Session.post")
    def test_update_sends_to_correct_endpoint(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Update sent to ApiPolicyRule/{ruleId}/update."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"ruleId": "rule-001"}
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        api_client.update_policy_rule("rule-001", {"limit": 500})

        call_url = mock_post.call_args[0][0]
        assert "ApiPolicyRule/rule-001/update" in call_url

    @patch("requests.Session.post")
    def test_query_rule_before_update(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Rule can be queried before update."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "numberOfResults": 1,
            "result": [{"ruleId": "rule-001", "limit": 1000}],
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.query_policy_rules()

        assert result["numberOfResults"] == 1

    @patch("requests.Session.post")
    def test_update_nonexistent_rule_returns_404(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Updating non-existent rule returns 404."""
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_response.raise_for_status.side_effect = requests.HTTPError("404 Not Found")
        mock_post.return_value = mock_response

        with pytest.raises(requests.HTTPError, match="404"):
            api_client.update_policy_rule("nonexistent", {"limit": 500})


class TestPolicyRuleDeletion:
    """TC #22: Ensure rule removal."""

    @patch("requests.Session.delete")
    def test_delete_rule(
        self, mock_delete: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Rule deleted successfully."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.raise_for_status.return_value = None
        mock_delete.return_value = mock_response

        response = api_client.delete_policy_rule("rule-to-delete")

        assert response.status_code == 200

    @patch("requests.Session.delete")
    def test_delete_sends_to_correct_endpoint(
        self, mock_delete: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """DELETE sent to ApiPolicyRule/{ruleId}."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.raise_for_status.return_value = None
        mock_delete.return_value = mock_response

        api_client.delete_policy_rule("rule-del-001")

        call_url = mock_delete.call_args[0][0]
        assert "ApiPolicyRule/rule-del-001" in call_url

    @patch("requests.Session.post")
    def test_verify_rule_removed(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Rule not in query results after deletion."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"numberOfResults": 0, "result": []}
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.query_policy_rules()

        assert result["numberOfResults"] == 0

    @patch("requests.Session.delete")
    def test_detach_rule_before_deletion(
        self, mock_delete: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Rule with active attachments returns 409."""
        mock_response = MagicMock()
        mock_response.status_code = 409
        mock_response.raise_for_status.side_effect = requests.HTTPError(
            "409 Conflict: Rule attached to active APIs"
        )
        mock_delete.return_value = mock_response

        with pytest.raises(requests.HTTPError, match="409"):
            api_client.delete_policy_rule("rule-attached")

    @patch("requests.Session.delete")
    def test_delete_nonexistent_rule_returns_404(
        self, mock_delete: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Deleting non-existent rule returns 404."""
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_response.raise_for_status.side_effect = requests.HTTPError("404 Not Found")
        mock_delete.return_value = mock_response

        with pytest.raises(requests.HTTPError, match="404"):
            api_client.delete_policy_rule("nonexistent")
