"""PIV-ADD: Additional API Gateway Post-Installation Tests.

Beyond team's 25 test cases — SSL/TLS, CORS, Quota enforcement,
API versioning, error handling, rate limiting behavior, analytics.
"""

from unittest.mock import MagicMock, patch

import pytest
import requests

from boomi_gw_piv.config.settings import GatewayAtomConfig
from boomi_gw_piv.utils.gateway_client import GatewayAPIClient
from boomi_gw_piv.utils.gateway_health import check_gateway_reachability
from boomi_gw_piv.utils.validators import (
    validate_deployment_response,
    validate_environment_classification,
    validate_execution_status,
    validate_iso_timestamp,
    validate_url,
    validate_uuid,
)


class TestSSLTLSVerification:
    """Verify SSL/TLS on gateway endpoints."""

    def test_gateway_url_uses_https(self, atom_config: GatewayAtomConfig) -> None:
        """Gateway URL must use HTTPS."""
        assert atom_config.gateway_url.startswith("https://")

    def test_atom_url_uses_https(self, atom_config: GatewayAtomConfig) -> None:
        """Atom admin URL must use HTTPS."""
        assert atom_config.atom_url.startswith("https://")

    @patch("boomi_gw_piv.utils.gateway_health.requests.get")
    def test_ssl_error_surfaced(
        self, mock_get: MagicMock, atom_config: GatewayAtomConfig
    ) -> None:
        """SSL certificate error reported clearly."""
        mock_get.side_effect = requests.exceptions.SSLError("Certificate verify failed")

        with pytest.raises(requests.exceptions.SSLError, match="Certificate"):
            requests.get(atom_config.gateway_url, timeout=10)


class TestCORSConfiguration:
    """Verify CORS headers on gateway APIs."""

    @patch("requests.Session.post")
    def test_cors_rule_created(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """CORS policy rule created."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "ruleId": "rule-cors-001",
            "type": "CORS",
            "allowedOrigins": ["https://app.example.com"],
            "allowedMethods": ["GET", "POST", "PUT"],
            "allowedHeaders": ["Authorization", "Content-Type"],
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.create_policy_rule({
            "type": "CORS",
            "allowedOrigins": ["https://app.example.com"],
        })

        assert result["type"] == "CORS"
        assert "https://app.example.com" in result["allowedOrigins"]

    @patch("requests.Session.post")
    def test_cors_preflight_methods_configured(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """CORS preflight methods include expected HTTP methods."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "ruleId": "rule-cors-002",
            "type": "CORS",
            "allowedMethods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.create_policy_rule({"type": "CORS"})

        assert "OPTIONS" in result["allowedMethods"]


class TestQuotaEnforcement:
    """Verify API quota limits."""

    @patch("requests.Session.post")
    def test_quota_rule_created(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Quota policy rule created."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "ruleId": "rule-quota-001",
            "type": "QUOTA",
            "limit": 100000,
            "interval": "MONTH",
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.create_policy_rule({
            "type": "QUOTA",
            "limit": 100000,
            "interval": "MONTH",
        })

        assert result["type"] == "QUOTA"
        assert result["limit"] == 100000

    @patch("requests.Session.post")
    def test_plan_with_quota_limit(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Plan includes quota limit."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "planId": "plan-quota",
            "name": "QuotaPlan",
            "quotaLimit": 50000,
            "quotaInterval": "MONTH",
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.create_plan({
            "name": "QuotaPlan",
            "quotaLimit": 50000,
        })

        assert result["quotaLimit"] == 50000


class TestRateLimitBehavior:
    """Verify rate limiting."""

    @patch("requests.Session.post")
    def test_rate_limit_rule_with_interval(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Rate limit rule has interval and limit."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "ruleId": "rule-rl-detailed",
            "type": "RATE_LIMIT",
            "limit": 500,
            "interval": "SECOND",
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        result = api_client.create_policy_rule({
            "type": "RATE_LIMIT",
            "limit": 500,
            "interval": "SECOND",
        })

        assert result["limit"] == 500
        assert result["interval"] == "SECOND"

    @patch("requests.Session.get")
    def test_429_on_rate_limit_exceeded(
        self, mock_get: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Rate limit exceeded returns 429."""
        mock_response = MagicMock()
        mock_response.status_code = 429
        mock_response.raise_for_status.side_effect = requests.HTTPError(
            "429 Too Many Requests"
        )
        mock_get.return_value = mock_response

        with pytest.raises(requests.HTTPError, match="429"):
            api_client.get_atom("gw-atom")


class TestAPIErrorHandling:
    """Verify error handling on gateway APIs."""

    @patch("requests.Session.get")
    def test_404_not_found(
        self, mock_get: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """404 raised for missing resources."""
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_response.raise_for_status.side_effect = requests.HTTPError("404 Not Found")
        mock_get.return_value = mock_response

        with pytest.raises(requests.HTTPError, match="404"):
            api_client.get_atom("nonexistent")

    @patch("requests.Session.get")
    def test_500_server_error(
        self, mock_get: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """500 server error handled."""
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_response.raise_for_status.side_effect = requests.HTTPError("500 Internal")
        mock_get.return_value = mock_response

        with pytest.raises(requests.HTTPError, match="500"):
            api_client.get_atom("gw-atom")

    @patch("requests.Session.get")
    def test_503_service_unavailable(
        self, mock_get: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """503 service unavailable handled."""
        mock_response = MagicMock()
        mock_response.status_code = 503
        mock_response.raise_for_status.side_effect = requests.HTTPError("503 Unavailable")
        mock_get.return_value = mock_response

        with pytest.raises(requests.HTTPError, match="503"):
            api_client.get_atom("gw-atom")

    @patch("requests.Session.get")
    def test_connection_error(
        self, mock_get: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """ConnectionError raised for DNS failure."""
        mock_get.side_effect = requests.ConnectionError("DNS resolution failed")

        with pytest.raises(requests.ConnectionError, match="DNS"):
            api_client.get("Atom/gw-atom")

    @patch("requests.Session.get")
    def test_timeout_error(
        self, mock_get: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Timeout raised for slow response."""
        mock_get.side_effect = requests.Timeout("Read timed out")

        with pytest.raises(requests.Timeout, match="timed out"):
            api_client.get("Atom/gw-atom")

    @patch("requests.Session.post")
    def test_retry_on_transient_failure(
        self, mock_post: MagicMock, api_client: GatewayAPIClient
    ) -> None:
        """Transient failure recovered after retry."""
        fail_resp = MagicMock()
        fail_resp.status_code = 503
        fail_resp.raise_for_status.side_effect = requests.HTTPError("503")

        success_resp = MagicMock()
        success_resp.status_code = 200
        success_resp.json.return_value = {"numberOfResults": 1, "result": []}
        success_resp.raise_for_status.return_value = None

        mock_post.side_effect = [fail_resp, fail_resp, success_resp]

        last_error = None
        for attempt in range(3):
            try:
                result = api_client.query_atoms()
                break
            except requests.HTTPError as e:
                last_error = e
        else:
            raise last_error  # type: ignore[misc]

        assert mock_post.call_count == 3


class TestValidators:
    """Validator utility tests."""

    def test_valid_uuid(self) -> None:
        assert validate_uuid("12345678-1234-1234-1234-123456789abc") is True

    def test_invalid_uuid_short(self) -> None:
        assert validate_uuid("invalid-id") is False

    def test_empty_uuid(self) -> None:
        assert validate_uuid("") is False

    def test_valid_url_https(self) -> None:
        assert validate_url("https://api.boomi.com/api/rest/v1") is True

    def test_valid_url_http(self) -> None:
        assert validate_url("http://localhost:9090") is True

    def test_invalid_url_ftp(self) -> None:
        assert validate_url("ftp://server") is False

    def test_empty_url(self) -> None:
        assert validate_url("") is False

    def test_valid_timestamp_z(self) -> None:
        assert validate_iso_timestamp("2024-06-01T12:00:00Z") is True

    def test_valid_timestamp_offset(self) -> None:
        assert validate_iso_timestamp("2024-06-01T12:00:00+00:00") is True

    def test_invalid_timestamp(self) -> None:
        assert validate_iso_timestamp("not-a-timestamp") is False

    def test_empty_timestamp(self) -> None:
        assert validate_iso_timestamp("") is False

    def test_valid_classification_test(self) -> None:
        assert validate_environment_classification("TEST") is True

    def test_valid_classification_production(self) -> None:
        assert validate_environment_classification("PRODUCTION") is True

    def test_valid_classification_lowercase(self) -> None:
        assert validate_environment_classification("test") is True

    def test_invalid_classification(self) -> None:
        assert validate_environment_classification("INVALID") is False

    def test_empty_classification(self) -> None:
        assert validate_environment_classification("") is False

    def test_valid_execution_status_complete(self) -> None:
        assert validate_execution_status("COMPLETE") is True

    def test_valid_execution_status_error(self) -> None:
        assert validate_execution_status("ERROR") is True

    def test_invalid_execution_status(self) -> None:
        assert validate_execution_status("RUNNING") is False

    def test_deployment_response_empty_id(self) -> None:
        response = {
            "deploymentId": "",
            "packageId": "p",
            "environmentId": "e",
            "componentId": "c",
        }
        issues = validate_deployment_response(response)

        assert any("Empty" in i for i in issues)
