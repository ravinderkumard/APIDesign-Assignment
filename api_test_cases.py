"""3.3 API testing: the test cases, defined once.

The same cases are used to build the Postman collection (build_postman_collection.py)
and to run the tests from Python (run_api_tests.py).

Values written as {{name}} are variables. Some are filled in by earlier tests,
which save an ID from their response (the "capture" setting).

Checks on the response body:
  ("is_int",)              the body is a whole number
  ("list_min", n)          the body is a list with at least n items
  ("list_len", n)          the body is a list with exactly n items
  ("field", path, value)   the value at path equals value, e.g. "0.name" or "state.type"
"""

FLOW_NAME = "churn-data-pipeline"
DEPLOYMENT_NAME = "churn-pipeline-every-2-min"
MISSING_ID = "00000000-0000-0000-0000-000000000000"

# auth: "valid" sends the real key, "invalid" sends a wrong key, "none" sends no key.
SUCCESS_TESTS = [
    {"name": "Count flows", "method": "POST", "path": "flows/count",
     "body": {}, "status": 200, "checks": [("is_int",)]},

    {"name": "Filter flows by name", "method": "POST", "path": "flows/filter",
     "body": {"flows": {"name": {"any_": [FLOW_NAME]}}, "limit": 1},
     "status": 200,
     "checks": [("list_min", 1), ("field", "0.name", FLOW_NAME)],
     "capture": {"flow_id": "0.id"}},

    {"name": "Filter deployments of the flow", "method": "POST", "path": "deployments/filter",
     "body": {"flows": {"id": {"any_": ["{{flow_id}}"]}}, "limit": 1},
     "status": 200,
     "checks": [("list_min", 1), ("field", "0.name", DEPLOYMENT_NAME)],
     "capture": {"deployment_id": "0.id"}},

    {"name": "Filter latest completed flow runs", "method": "POST", "path": "flow_runs/filter",
     "body": {"flows": {"id": {"any_": ["{{flow_id}}"]}},
              "flow_runs": {"state": {"type": {"any_": ["COMPLETED"]}}},
              "sort": "START_TIME_DESC", "limit": 5},
     "status": 200,
     "checks": [("list_min", 1), ("field", "0.state.type", "COMPLETED")],
     "capture": {"flow_run_id": "0.id"}},

    {"name": "Get flow by ID", "method": "GET", "path": "flows/{{flow_id}}",
     "status": 200, "checks": [("field", "name", FLOW_NAME)]},

    {"name": "Get deployment by ID", "method": "GET", "path": "deployments/{{deployment_id}}",
     "status": 200, "checks": [("field", "name", DEPLOYMENT_NAME), ("field", "paused", False)]},

    {"name": "Get flow run by ID", "method": "GET", "path": "flow_runs/{{flow_run_id}}",
     "status": 200, "checks": [("field", "state.type", "COMPLETED")]},

    {"name": "Filter task runs of the flow run", "method": "POST", "path": "task_runs/filter",
     "body": {"flow_runs": {"id": {"any_": ["{{flow_run_id}}"]}}},
     "status": 200, "checks": [("list_len", 5)]},

    {"name": "Filter logs of the flow run", "method": "POST", "path": "logs/filter",
     "body": {"logs": {"flow_run_id": {"any_": ["{{flow_run_id}}"]}}, "limit": 200},
     "status": 200, "checks": [("list_min", 1)]},
]

ERROR_TESTS = [
    {"name": "Wrong API key", "method": "POST", "path": "flows/count",
     "body": {}, "auth": "invalid", "status": 401, "checks": []},

    {"name": "No API key", "method": "POST", "path": "flows/count",
     "body": {}, "auth": "none", "status": 401, "checks": []},

    {"name": "Flow ID that does not exist", "method": "GET", "path": f"flows/{MISSING_ID}",
     "status": 404, "checks": []},

    {"name": "Invalid request body", "method": "POST", "path": "flow_runs/filter",
     "body": {"limit": "abc"}, "status": 422, "checks": []},
]
