"""Shared fixtures for Boomi API Gateway PIV tests."""

import pytest

from boomi_gw_piv.config.settings import GatewayAPIConfig, GatewayAtomConfig, GatewayPIVConfig
from boomi_gw_piv.utils.gateway_client import GatewayAPIClient


@pytest.fixture
def atom_config() -> GatewayAtomConfig:
    """Provide a test GatewayAtomConfig with known values."""
    return GatewayAtomConfig(
        atom_url="https://gateway-test.example.com:9090",
        atom_id="12345678-1234-1234-1234-123456789abc",
        environment="Test",
        gateway_url="https://gateway-test.example.com:9093",
    )


@pytest.fixture
def api_config() -> GatewayAPIConfig:
    """Provide a test GatewayAPIConfig with known values."""
    return GatewayAPIConfig(
        base_url="https://api.boomi.com/api/rest/v1",
        account_id="BOOMI_ACCOUNT-XXXXXX",
        username="user@example.com",
        api_token="test-api-token-abcdef1234567890",
        timeout=30,
    )


@pytest.fixture
def piv_config(atom_config: GatewayAtomConfig, api_config: GatewayAPIConfig) -> GatewayPIVConfig:
    """Provide a test GatewayPIVConfig."""
    return GatewayPIVConfig(atom=atom_config, api=api_config)


@pytest.fixture
def api_client(api_config: GatewayAPIConfig) -> GatewayAPIClient:
    """Provide a GatewayAPIClient instance for testing."""
    return GatewayAPIClient(api_config)
