"""3.2 API access: retrieve and display application details from the Prefect API.

Details shown:
  1. The flow
  2. The deployment and its schedule
  3. Flow run totals by state, and recent runs
  4. The task runs of the latest completed run
  5. Key log messages from that run
"""

import sys
from datetime import datetime
from pathlib import Path

import httpx

from api_client import call, get_credentials, make_client

OUTPUT_FILE = Path(__file__).parent / "outputs" / "api" / "application_details.txt"
FLOW_NAME = "churn-data-pipeline"
RUN_STATES = ["COMPLETED", "RUNNING", "SCHEDULED", "FAILED", "CRASHED"]
KEY_LOG_WORDS = ("Loaded", "filled", "Model test ROC AUC", "Top 5 features", "Pipeline finished")

report: list[str] = []


def show(line: str = "") -> None:
    """Print a line and keep it for the saved report."""
    print(line)
    report.append(line)


def fetch(client: httpx.Client, method: str, path: str, body: dict | None = None):
    """Send a request and return the JSON, or stop with the status code."""
    response = call(client, method, path, body)
    if response is None:
        sys.exit(f"Could not reach the API for {method} /{path}")
    if not response.is_success:
        sys.exit(f"{method} /{path} failed with HTTP {response.status_code}")
    show(f"    [{method} /{path} -> HTTP {response.status_code}]")
    return response.json()


def when(timestamp: str | None) -> str:
    if not timestamp:
        return "-"
    return datetime.fromisoformat(timestamp).strftime("%Y-%m-%d %H:%M:%S UTC")


def heading(number: int, title: str) -> None:
    show(f"\n{number}. {title}")


def show_flow(client: httpx.Client) -> str:
    heading(1, "Flow")
    flows = fetch(client, "POST", "flows/filter",
                  {"flows": {"name": {"any_": [FLOW_NAME]}}, "limit": 1})
    if not flows:
        sys.exit(f"Flow '{FLOW_NAME}' not found")
    flow = flows[0]
    show(f"    Name:    {flow['name']}")
    show(f"    ID:      {flow['id']}")
    show(f"    Created: {when(flow['created'])}")
    return flow["id"]


def show_deployment(client: httpx.Client, flow_id: str) -> None:
    heading(2, "Deployment")
    deployments = fetch(client, "POST", "deployments/filter",
                        {"flows": {"id": {"any_": [flow_id]}}, "limit": 1})
    if not deployments:
        sys.exit("No deployment found for the flow")
    deployment = deployments[0]
    schedule = (deployment.get("schedules") or [{}])[0]
    interval = (schedule.get("schedule") or {}).get("interval")
    show(f"    Name:        {deployment['name']}")
    show(f"    Status:      {deployment.get('status')}")
    show(f"    Entrypoint:  {deployment.get('entrypoint')}")
    show(f"    Schedule:    every {interval / 60:g} minutes "
         f"({'active' if schedule.get('active') else 'inactive'})" if interval
         else "    Schedule:    none")
    show(f"    Paused:      {deployment.get('paused')}")
    show(f"    Tags:        {', '.join(deployment.get('tags') or []) or '-'}")


def show_run_summary(client: httpx.Client, flow_id: str) -> dict | None:
    heading(3, "Flow runs")
    show("    Runs by state:")
    for state in RUN_STATES:
        count = fetch(client, "POST", "flow_runs/count", {
            "flows": {"id": {"any_": [flow_id]}},
            "flow_runs": {"state": {"type": {"any_": [state]}}}})
        show(f"      {state:<10} {count}")

    finished = fetch(client, "POST", "flow_runs/filter", {
        "flows": {"id": {"any_": [flow_id]}},
        "flow_runs": {"state": {"type": {"any_": ["COMPLETED"]}}},
        "sort": "START_TIME_DESC", "limit": 5})
    show("\n    Latest completed runs:")
    show(f"      {'Name':<24}{'Started':<26}{'Seconds'}")
    for run in finished:
        show(f"      {run['name']:<24}{when(run['start_time']):<26}{run['total_run_time']:.1f}")
    return finished[0] if finished else None


def show_task_runs(client: httpx.Client, run: dict) -> None:
    heading(4, f"Task runs of the latest completed run ({run['name']})")
    tasks = fetch(client, "POST", "task_runs/filter", {
        "flow_runs": {"id": {"any_": [run["id"]]}},
        "sort": "EXPECTED_START_TIME_ASC"})
    show(f"      {'Task':<22}{'State':<12}{'Seconds'}")
    for task in tasks:
        show(f"      {task['name']:<22}{task['state']['type']:<12}{task['total_run_time']:.1f}")


def show_logs(client: httpx.Client, run: dict) -> None:
    heading(5, f"Key log messages from {run['name']}")
    logs = fetch(client, "POST", "logs/filter", {
        "logs": {"flow_run_id": {"any_": [run["id"]]}},
        "sort": "TIMESTAMP_ASC", "limit": 200})
    shown = [log for log in logs if any(word in log["message"] for word in KEY_LOG_WORDS)]
    for log in shown:
        show(f"      {log['timestamp'][11:19]}  {log['message'][:100]}")
    show(f"    ({len(shown)} of {len(logs)} log lines shown)")


def main() -> None:
    api_url, api_key = get_credentials()
    show("Application details from the Prefect Cloud API")
    with make_client(api_url, api_key) as client:
        flow_id = show_flow(client)
        show_deployment(client, flow_id)
        latest = show_run_summary(client, flow_id)
        if latest:
            show_task_runs(client, latest)
            show_logs(client, latest)
        else:
            show("\nNo completed runs yet, so task runs and logs are skipped.")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text("\n".join(report) + "\n")
    print(f"\nSaved to {OUTPUT_FILE.relative_to(Path(__file__).parent)}")


if __name__ == "__main__":
    main()
