"""Boomi API Gateway management client for PIV tests."""

from typing import Any, Optional

import requests
from requests.auth import HTTPBasicAuth

from boomi_gw_piv.config.settings import GatewayAPIConfig


class GatewayAPIClient:
    """Client for interacting with the Boomi AtomSphere API for Gateway management."""

    def __init__(self, config: GatewayAPIConfig) -> None:
        self.config = config
        self.base_url = f"{config.base_url}/{config.account_id}"
        self.auth = HTTPBasicAuth(config.username, config.api_token)
        self.session = requests.Session()
        self.session.auth = self.auth
        self.session.headers.update(
            {"Content-Type": "application/json", "Accept": "application/json"}
        )

    def get(self, endpoint: str, params: Optional[dict[str, Any]] = None) -> requests.Response:
        """Perform a GET request."""
        url = f"{self.base_url}/{endpoint}"
        return self.session.get(url, params=params, timeout=self.config.timeout)

    def post(self, endpoint: str, data: Optional[dict[str, Any]] = None) -> requests.Response:
        """Perform a POST request."""
        url = f"{self.base_url}/{endpoint}"
        return self.session.post(url, json=data, timeout=self.config.timeout)

    def delete(self, endpoint: str) -> requests.Response:
        """Perform a DELETE request."""
        url = f"{self.base_url}/{endpoint}"
        return self.session.delete(url, timeout=self.config.timeout)

    def put(self, endpoint: str, data: Optional[dict[str, Any]] = None) -> requests.Response:
        """Perform a PUT request."""
        url = f"{self.base_url}/{endpoint}"
        return self.session.put(url, json=data, timeout=self.config.timeout)

    # --- Atom / Gateway operations ---

    def get_atom(self, atom_id: str) -> dict[str, Any]:
        """Retrieve Atom details."""
        response = self.get(f"Atom/{atom_id}")
        response.raise_for_status()
        return response.json()

    def query_atoms(self, query_filter: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        """Query Atoms."""
        response = self.post("Atom/query", data=query_filter or {})
        response.raise_for_status()
        return response.json()

    def create_atom(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Create an Atom."""
        response = self.post("Atom", data=payload)
        response.raise_for_status()
        return response.json()

    def update_atom(self, atom_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        """Update Atom properties."""
        response = self.post(f"Atom/{atom_id}/update", data=payload)
        response.raise_for_status()
        return response.json()

    def delete_atom(self, atom_id: str) -> requests.Response:
        """Delete an Atom."""
        response = self.delete(f"Atom/{atom_id}")
        response.raise_for_status()
        return response

    # --- Environment operations ---

    def get_environment(self, environment_id: str) -> dict[str, Any]:
        """Retrieve Environment details."""
        response = self.get(f"Environment/{environment_id}")
        response.raise_for_status()
        return response.json()

    def create_environment(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Create an Environment."""
        response = self.post("Environment", data=payload)
        response.raise_for_status()
        return response.json()

    def update_environment(self, env_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        """Update an Environment."""
        response = self.post(f"Environment/{env_id}/update", data=payload)
        response.raise_for_status()
        return response.json()

    def delete_environment(self, environment_id: str) -> requests.Response:
        """Delete an Environment."""
        response = self.delete(f"Environment/{environment_id}")
        response.raise_for_status()
        return response

    def migrate_environment(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Migrate environment to gateway."""
        response = self.post("EnvironmentMapExtensions", data=payload)
        response.raise_for_status()
        return response.json()

    # --- Deployed Package operations ---

    def deploy_package(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Deploy a packaged component."""
        response = self.post("DeployedPackage", data=payload)
        response.raise_for_status()
        return response.json()

    def undeploy_package(self, deployed_package_id: str) -> requests.Response:
        """Undeploy (delete) a deployed package."""
        response = self.delete(f"DeployedPackage/{deployed_package_id}")
        response.raise_for_status()
        return response

    def query_deployed_packages(
        self, query_filter: Optional[dict[str, Any]] = None
    ) -> dict[str, Any]:
        """Query deployed packages."""
        response = self.post("DeployedPackage/query", data=query_filter or {})
        response.raise_for_status()
        return response.json()

    # --- RBAC operations ---

    def create_role(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Create an RBAC role."""
        response = self.post("Role", data=payload)
        response.raise_for_status()
        return response.json()

    def query_roles(self, query_filter: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        """Query roles."""
        response = self.post("Role/query", data=query_filter or {})
        response.raise_for_status()
        return response.json()

    def assign_user_role(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Assign a user to a role."""
        response = self.post("UserRole", data=payload)
        response.raise_for_status()
        return response.json()

    def delete_user_role(self, user_id: str, role_id: str) -> requests.Response:
        """Delete a user role mapping."""
        response = self.delete(f"UserRole/{user_id}/{role_id}")
        response.raise_for_status()
        return response

    def query_user_roles(
        self, query_filter: Optional[dict[str, Any]] = None
    ) -> dict[str, Any]:
        """Query user role mappings."""
        response = self.post("UserRole/query", data=query_filter or {})
        response.raise_for_status()
        return response.json()

    # --- API Gateway Management (Applications, Plans, Policies) ---

    def create_application(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Create an API Gateway application."""
        response = self.post("ApiApplication", data=payload)
        response.raise_for_status()
        return response.json()

    def delete_application(self, app_id: str) -> requests.Response:
        """Delete an API Gateway application."""
        response = self.delete(f"ApiApplication/{app_id}")
        response.raise_for_status()
        return response

    def query_applications(
        self, query_filter: Optional[dict[str, Any]] = None
    ) -> dict[str, Any]:
        """Query API Gateway applications."""
        response = self.post("ApiApplication/query", data=query_filter or {})
        response.raise_for_status()
        return response.json()

    def create_plan(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Create an API plan."""
        response = self.post("ApiPlan", data=payload)
        response.raise_for_status()
        return response.json()

    def update_plan(self, plan_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        """Update an API plan."""
        response = self.post(f"ApiPlan/{plan_id}/update", data=payload)
        response.raise_for_status()
        return response.json()

    def delete_plan(self, plan_id: str) -> requests.Response:
        """Delete an API plan."""
        response = self.delete(f"ApiPlan/{plan_id}")
        response.raise_for_status()
        return response

    def query_plans(self, query_filter: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        """Query API plans."""
        response = self.post("ApiPlan/query", data=query_filter or {})
        response.raise_for_status()
        return response.json()

    def create_policy_rule(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Create an API policy rule."""
        response = self.post("ApiPolicyRule", data=payload)
        response.raise_for_status()
        return response.json()

    def update_policy_rule(self, rule_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        """Update an API policy rule."""
        response = self.post(f"ApiPolicyRule/{rule_id}/update", data=payload)
        response.raise_for_status()
        return response.json()

    def delete_policy_rule(self, rule_id: str) -> requests.Response:
        """Delete an API policy rule."""
        response = self.delete(f"ApiPolicyRule/{rule_id}")
        response.raise_for_status()
        return response

    def query_policy_rules(
        self, query_filter: Optional[dict[str, Any]] = None
    ) -> dict[str, Any]:
        """Query API policy rules."""
        response = self.post("ApiPolicyRule/query", data=query_filter or {})
        response.raise_for_status()
        return response.json()

    # --- Gateway health ---

    def get_gateway_health(self, atom_id: str) -> dict[str, Any]:
        """Get gateway health status."""
        response = self.get(f"Atom/{atom_id}")
        response.raise_for_status()
        return response.json()

    def query_api_components(
        self, query_filter: Optional[dict[str, Any]] = None
    ) -> dict[str, Any]:
        """Query deployed API components."""
        response = self.post("ApiDeployment/query", data=query_filter or {})
        response.raise_for_status()
        return response.json()
