"""Validation utilities for Boomi API Gateway PIV tests."""

import re
from datetime import datetime, timezone
from typing import Any


_UUID_PATTERN = re.compile(
    r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$"
)

_VALID_CLASSIFICATIONS = {"TEST", "PRODUCTION", "STAGING", "DEVELOPMENT"}

_VALID_EXECUTION_STATUSES = {
    "COMPLETE", "COMPLETE_WARN", "ERROR", "ABORTED",
    "DISCARDED", "INPROCESS", "STARTED",
}

_VALID_POLICY_TYPES = {
    "RATE_LIMIT", "IP_FILTER", "AUTHENTICATION",
    "CORS", "QUOTA", "CUSTOM",
}


def validate_uuid(value: str) -> bool:
    """Validate a UUID format string."""
    if not value:
        return False
    return bool(_UUID_PATTERN.match(value))


def validate_url(value: str) -> bool:
    """Validate HTTP/HTTPS URL format."""
    if not value:
        return False
    return value.startswith(("http://", "https://"))


def validate_iso_timestamp(value: str) -> bool:
    """Validate an ISO 8601 timestamp."""
    if not value:
        return False
    try:
        value = value.replace("Z", "+00:00")
        datetime.fromisoformat(value)
        return True
    except (ValueError, TypeError):
        return False


def validate_environment_classification(classification: str) -> bool:
    """Validate environment classification."""
    if not classification:
        return False
    return classification.upper() in _VALID_CLASSIFICATIONS


def validate_execution_status(status: str) -> bool:
    """Validate execution status string."""
    return status in _VALID_EXECUTION_STATUSES


def validate_policy_type(policy_type: str) -> bool:
    """Validate API policy rule type."""
    if not policy_type:
        return False
    return policy_type.upper() in _VALID_POLICY_TYPES


def validate_deployment_response(response: dict[str, Any]) -> list[str]:
    """Validate deployment response has required fields."""
    issues: list[str] = []
    required_fields = ["deploymentId", "packageId", "environmentId", "componentId"]
    for field in required_fields:
        if field not in response:
            issues.append(f"Missing required field: {field}")
        elif not response[field]:
            issues.append(f"Empty {field}")
    return issues


def validate_gateway_health_response(response: dict[str, Any]) -> list[str]:
    """Validate gateway health response."""
    issues: list[str] = []
    if response.get("status") != "ONLINE":
        issues.append(f"Gateway not ONLINE, status: {response.get('status')}")
    if not response.get("currentVersion"):
        issues.append("Missing currentVersion")
    return issues


def validate_application_response(response: dict[str, Any]) -> list[str]:
    """Validate application creation response."""
    issues: list[str] = []
    required = ["applicationId", "name"]
    for field in required:
        if field not in response:
            issues.append(f"Missing required field: {field}")
        elif not response[field]:
            issues.append(f"Empty {field}")
    return issues


def validate_plan_response(response: dict[str, Any]) -> list[str]:
    """Validate plan response."""
    issues: list[str] = []
    required = ["planId", "name"]
    for field in required:
        if field not in response:
            issues.append(f"Missing required field: {field}")
        elif not response[field]:
            issues.append(f"Empty {field}")
    return issues
