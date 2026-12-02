"""3.3 API testing: build the Postman collection and environment files.

Run this script, then import the two files in the postman/ folder into Postman.
The environment file has no secrets in it: you enter the API key in Postman.
"""

import json
from pathlib import Path

from api_test_cases import ERROR_TESTS, SUCCESS_TESTS

OUTPUT_DIR = Path(__file__).parent / "postman"
COLLECTION_FILE = OUTPUT_DIR / "prefect_cloud_api.postman_collection.json"
ENVIRONMENT_FILE = OUTPUT_DIR / "prefect_cloud.postman_environment.json"

HELPER = "const at = (obj, path) => path.split('.').reduce((o, k) => (o == null ? undefined : o[k]), obj);"


def js(value) -> str:
    return json.dumps(value)


def check_script(check: tuple) -> list[str]:
    kind = check[0]
    if kind == "is_int":
        return ["pm.test('Response is a number', function () { pm.expect(json).to.be.a('number'); });"]
    if kind == "list_min":
        return [f"pm.test('At least {check[1]} item(s) returned', function () {{ "
                f"pm.expect(json).to.be.an('array'); pm.expect(json.length).to.be.at.least({check[1]}); }});"]
    if kind == "list_len":
        return [f"pm.test('Exactly {check[1]} item(s) returned', function () {{ "
                f"pm.expect(json).to.be.an('array'); pm.expect(json).to.have.lengthOf({check[1]}); }});"]
    if kind == "field":
        return [f"pm.test('{check[1]} is {check[2]}', function () {{ "
                f"pm.expect(at(json, {js(check[1])})).to.eql({js(check[2])}); }});"]
    raise ValueError(f"Unknown check: {kind}")


def test_script(test: dict) -> list[str]:
    lines = [f"pm.test('Status code is {test['status']}', function () {{ "
             f"pm.response.to.have.status({test['status']}); }});"]
    if test["checks"] or test.get("capture"):
        lines += [HELPER, "if (pm.response.code === " + str(test["status"]) + ") {",
                  "const json = pm.response.json();"]
        for check in test["checks"]:
            lines += check_script(check)
        for name, path in (test.get("capture") or {}).items():
            lines.append(f"pm.collectionVariables.set({js(name)}, at(json, {js(path)}));")
        lines.append("}")
    return lines


def make_item(test: dict) -> dict:
    parts = test["path"].split("/")
    request = {
        "method": test["method"],
        "header": [],
        "url": {"raw": "{{base_url}}/" + test["path"], "host": ["{{base_url}}"], "path": parts},
    }
    if "body" in test:
        request["body"] = {"mode": "raw", "raw": json.dumps(test["body"], indent=2),
                           "options": {"raw": {"language": "json"}}}

    auth = test.get("auth", "valid")
    if auth == "none":
        request["auth"] = {"type": "noauth"}
    elif auth == "invalid":
        request["auth"] = {"type": "bearer",
                           "bearer": [{"key": "token", "value": "invalid-key", "type": "string"}]}

    return {"name": f"{test['name']} (expect {test['status']})",
            "request": request,
            "event": [{"listen": "test",
                       "script": {"type": "text/javascript", "exec": test_script(test)}}]}


def build_collection() -> dict:
    return {
        "info": {
            "name": "Prefect Cloud API tests",
            "description": "Tests for the churn-data-pipeline application. "
                           "Set base_url and api_key in the environment first. "
                           "Run the Success cases folder in order.",
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        },
        # Every request sends the key from the environment as a Bearer token.
        "auth": {"type": "bearer",
                 "bearer": [{"key": "token", "value": "{{api_key}}", "type": "string"}]},
        "item": [
            {"name": "Success cases", "item": [make_item(t) for t in SUCCESS_TESTS]},
            {"name": "Error cases", "item": [make_item(t) for t in ERROR_TESTS]},
        ],
    }


def build_environment() -> dict:
    return {
        "name": "Prefect Cloud",
        "values": [
            {"key": "base_url",
             "value": "https://api.prefect.cloud/api/accounts/<ACCOUNT_ID>/workspaces/<WORKSPACE_ID>",
             "type": "default", "enabled": True},
            {"key": "api_key", "value": "", "type": "secret", "enabled": True},
        ],
        "_postman_variable_scope": "environment",
    }


def main() -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)
    COLLECTION_FILE.write_text(json.dumps(build_collection(), indent=2) + "\n")
    ENVIRONMENT_FILE.write_text(json.dumps(build_environment(), indent=2) + "\n")
    count = len(SUCCESS_TESTS) + len(ERROR_TESTS)
    print(f"Wrote {COLLECTION_FILE.relative_to(Path(__file__).parent)} ({count} requests)")
    print(f"Wrote {ENVIRONMENT_FILE.relative_to(Path(__file__).parent)} (no secrets)")


if __name__ == "__main__":
    main()
