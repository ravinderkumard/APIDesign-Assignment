"""3.1 API access: authenticate to the Prefect Cloud API and check its endpoints.

The API key is read from a .env file next to this script (or from the
PREFECT_API_KEY environment variable, which takes priority). The key is never
printed. See .env.example for the file format.
"""

import os
import re
import stat
import sys
from pathlib import Path

import httpx
from dotenv import dotenv_values
from prefect.settings import PREFECT_API_URL

ENV_PATH = Path(__file__).parent / ".env"
PLACEHOLDER = "paste-your-key-here"
UUID = r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"
CLOUD_URL_PATTERN = re.compile(
    rf"https://api\.prefect\.cloud/api/accounts/{UUID}/workspaces/{UUID}")
TIMEOUT_SECONDS = 20

# Endpoints are relative to the workspace URL. Prefect uses POST for its
# "filter" and "count" searches, and GET to read one object by ID.
LIST_ENDPOINTS = [
    ("Flows", "POST", "flows/filter", {"limit": 5}),
    ("Deployments", "POST", "deployments/filter", {"limit": 5}),
    ("Flow runs", "POST", "flow_runs/filter",
     {"limit": 5, "sort": "START_TIME_DESC"}),
    ("Task runs", "POST", "task_runs/filter",
     {"limit": 5, "sort": "EXPECTED_START_TIME_DESC"}),
    ("Logs", "POST", "logs/filter", {"limit": 5, "sort": "TIMESTAMP_DESC"}),
    ("Flow run count", "POST", "flow_runs/count", {}),
    ("Work pools", "POST", "work_pools/filter", {"limit": 5}),
]


def get_credentials(env_path: Path = ENV_PATH) -> tuple[str, str]:
    """Return the API URL and key, or stop with a helpful message.

    The key must come from the environment or the .env file. The URL can also
    come from your Prefect login, because it is not a secret.
    """
    file_values = {}
    if env_path.exists():
        if env_path.stat().st_mode & (stat.S_IRWXG | stat.S_IRWXO):
            print(f"Warning: {env_path.name} can be read by other users. "
                  f"Run: chmod 600 {env_path.name}")
        file_values = dotenv_values(env_path)

    api_key = os.environ.get("PREFECT_API_KEY") or file_values.get("PREFECT_API_KEY")
    api_url = (os.environ.get("PREFECT_API_URL")
               or file_values.get("PREFECT_API_URL")
               or PREFECT_API_URL.value())

    if not api_key or api_key.strip() == PLACEHOLDER:
        sys.exit(f"No API key found. Put PREFECT_API_KEY=<your key> in {env_path.name} "
                 "(copy .env.example to .env first).")
    if not api_url:
        sys.exit(f"No API URL found. Add PREFECT_API_URL to {env_path.name} "
                 "or run 'prefect cloud login'.")

    api_url, api_key = api_url.strip(), api_key.strip()
    # Check the Prefect Cloud URL format without showing it, because a mistake
    # here can put the key into the URL.
    if "api.prefect.cloud" in api_url and not CLOUD_URL_PATTERN.fullmatch(api_url.rstrip("/")):
        sys.exit("PREFECT_API_URL is not in the expected format "
                 "(https://api.prefect.cloud/api/accounts/<account-id>/workspaces/<workspace-id>). "
                 f"Fix it in {env_path.name}, or delete that line to use your 'prefect cloud login' URL.")
    if api_key in api_url:
        sys.exit("PREFECT_API_URL contains the API key. Remove the key from the URL.")
    return api_url.rstrip("/") + "/", api_key


def make_client(api_url: str, api_key: str) -> httpx.Client:
    return httpx.Client(
        base_url=api_url,
        headers={"Authorization": f"Bearer {api_key}"},
        timeout=TIMEOUT_SECONDS,
    )


def call(client: httpx.Client, method: str, path: str, body: dict | None = None):
    """Send one request and return the response, or None if it could not be sent."""
    try:
        return client.request(method, path, json=body)
    except httpx.HTTPError as exc:
        print(f"  Request failed: {type(exc).__name__}: {exc}")
        return None


def describe(data) -> str:
    """Summarize a response body in a few words."""
    if isinstance(data, list):
        return f"{len(data)} items"
    if isinstance(data, int):
        return f"count = {data}"
    if isinstance(data, dict):
        return "object: " + ", ".join(list(data)[:4]) + ", ..."
    return type(data).__name__


def check_authentication(api_url: str, api_key: str) -> None:
    """Show that a valid key is accepted and a wrong key is rejected."""
    print("\n=== Authentication check ===")
    with make_client(api_url, api_key) as client:
        good = call(client, "POST", "flows/count", {})
    with make_client(api_url, "not-a-real-key") as client:
        bad = call(client, "POST", "flows/count", {})

    if good is not None:
        print(f"Valid key:   HTTP {good.status_code}")
    if bad is not None:
        print(f"Invalid key: HTTP {bad.status_code}")


def probe_endpoints(api_url: str, api_key: str) -> None:
    print("\n=== Endpoints ===")
    print(f"{'Name':<18}{'Request':<34}{'Status':<8}Result")
    first_ids = {}

    with make_client(api_url, api_key) as client:
        for name, method, path, body in LIST_ENDPOINTS:
            response = call(client, method, path, body)
            if response is None:
                continue
            data = response.json() if response.is_success else response.text[:60]
            result = describe(data) if response.is_success else data
            print(f"{name:<18}{method + ' /' + path:<34}{response.status_code:<8}{result}")
            if response.is_success and isinstance(data, list) and data:
                first_ids[path.split("/")[0]] = data[0]["id"]

        # Reading one object by its ID.
        for name, collection in [("One flow", "flows"),
                                 ("One deployment", "deployments"),
                                 ("One flow run", "flow_runs")]:
            object_id = first_ids.get(collection)
            if not object_id:
                continue
            path = f"{collection}/{object_id}"
            response = call(client, "GET", path)
            if response is not None:
                label = f"GET /{collection}/{{id}}"
                result = describe(response.json()) if response.is_success else response.text[:60]
                print(f"{name:<18}{label:<34}{response.status_code:<8}{result}")


def main() -> None:
    api_url, api_key = get_credentials()
    # Show the workspace URL without the account and workspace IDs.
    print("Prefect Cloud API:", api_url.split("/api/")[0] + "/api/accounts/<id>/workspaces/<id>/")
    print("API key: found (hidden)")
    check_authentication(api_url, api_key)
    probe_endpoints(api_url, api_key)


if __name__ == "__main__":
    main()
