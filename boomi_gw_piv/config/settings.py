"""Configuration settings for Boomi API Gateway PIV tests."""

import os
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class GatewayAtomConfig:
    """Configuration for the API Gateway Atom/Molecule."""

    atom_url: str = field(
        default_factory=lambda: os.getenv("BOOMI_GW_ATOM_URL", "https://localhost:9090")
    )
    atom_id: str = field(
        default_factory=lambda: os.getenv("BOOMI_GW_ATOM_ID", "")
    )
    environment: str = field(
        default_factory=lambda: os.getenv("BOOMI_GW_ENVIRONMENT", "Test")
    )
    gateway_url: str = field(
        default_factory=lambda: os.getenv("BOOMI_GATEWAY_URL", "https://localhost:9093")
    )


@dataclass
class GatewayAPIConfig:
    """Configuration for Boomi AtomSphere / API Management API access."""

    base_url: str = field(
        default_factory=lambda: os.getenv(
            "BOOMI_API_BASE_URL", "https://api.boomi.com/api/rest/v1"
        )
    )
    account_id: str = field(
        default_factory=lambda: os.getenv("BOOMI_ACCOUNT_ID", "")
    )
    username: str = field(
        default_factory=lambda: os.getenv("BOOMI_USERNAME", "")
    )
    api_token: str = field(
        default_factory=lambda: os.getenv("BOOMI_API_TOKEN", "")
    )
    timeout: int = field(
        default_factory=lambda: int(os.getenv("BOOMI_API_TIMEOUT", "30"))
    )


@dataclass
class GatewayPIVConfig:
    """Top-level configuration for all Gateway PIV tests."""

    atom: GatewayAtomConfig = field(default_factory=GatewayAtomConfig)
    api: GatewayAPIConfig = field(default_factory=GatewayAPIConfig)
    retry_attempts: int = field(
        default_factory=lambda: int(os.getenv("BOOMI_RETRY_ATTEMPTS", "3"))
    )
    retry_delay_seconds: float = field(
        default_factory=lambda: float(os.getenv("BOOMI_RETRY_DELAY", "5.0"))
    )


def load_config() -> GatewayPIVConfig:
    """Load Gateway PIV configuration from environment variables."""
    return GatewayPIVConfig()
