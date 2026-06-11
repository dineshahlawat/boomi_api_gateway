"""Gateway health check utilities."""

from dataclasses import dataclass
from enum import Enum
from typing import Optional

import requests

from boomi_gw_piv.config.settings import GatewayAtomConfig


class GatewayStatus(str, Enum):
    """Gateway Atom status enum."""

    ONLINE = "ONLINE"
    OFFLINE = "OFFLINE"
    PAUSED = "PAUSED"
    STOPPED = "STOPPED"
    DELETED = "DELETED"
    UNKNOWN = "UNKNOWN"


@dataclass
class GatewayHealthResult:
    """Result of a gateway health check."""

    status: GatewayStatus
    reachable: bool
    version: Optional[str] = None
    error: Optional[str] = None
    api_count: int = 0


def check_gateway_reachability(
    config: GatewayAtomConfig, timeout: int = 30
) -> GatewayHealthResult:
    """Check if the API Gateway Atom is reachable."""
    try:
        url = f"{config.atom_url}/_admin/status"
        response = requests.get(url, timeout=timeout, verify=False)
        if response.status_code == 200:
            return GatewayHealthResult(
                status=GatewayStatus.ONLINE,
                reachable=True,
                version=response.json().get("version"),
            )
        return GatewayHealthResult(
            status=GatewayStatus.UNKNOWN,
            reachable=True,
            error=f"Unexpected status code: {response.status_code}",
        )
    except requests.ConnectionError:
        return GatewayHealthResult(
            status=GatewayStatus.OFFLINE,
            reachable=False,
            error="Connection failed",
        )
    except requests.Timeout:
        return GatewayHealthResult(
            status=GatewayStatus.UNKNOWN,
            reachable=False,
            error="Connection timed out",
        )


def parse_gateway_status(data: dict) -> GatewayStatus:
    """Parse gateway status from API response."""
    status_str = data.get("status", "").upper()
    try:
        return GatewayStatus(status_str)
    except ValueError:
        return GatewayStatus.UNKNOWN
