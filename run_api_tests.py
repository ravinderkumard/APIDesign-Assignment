"""3.3 API testing: run the API test cases from Python.

This is the same set of tests as the Postman collection. Run it to check the
results before (or instead of) using Postman.
"""

import json
import re
import sys
from pathlib import Path

import httpx

from api_client import TIMEOUT_SECONDS, get_credentials
from api_test_cases import ERROR_TESTS, SUCCESS_TESTS

OUTPUT_FILE = Path(__file__).parent / "outputs" / "api" / "api_test_results.txt"
MISSING = object()


def fill(text: str, variables: dict) -> str:
    """Replace {{name}} with its value."""
    return re.sub(r"\{\{(\w+)\}\}", lambda m: str(variables.get(m.group(1), m.group(0))), text)


def value_at(data, path: str):
    """Follow a path such as '0.state.type' through lists and dicts."""
    for part in path.split("."):
        if isinstance(data, list) and part.isdigit() and int(part) < len(data):
            data = data[int(part)]
        elif isinstance(data, dict) and part in data:
            data = data[part]
        else:
            return MISSING
    return data


def run_check(check: tuple, data) -> str | None:
    """Return a problem description, or None if the check passes."""
    kind = check[0]
    if kind == "is_int":
        return None if isinstance(data, int) and not isinstance(data, bool) else "body is not a number"
    if kind in ("list_min", "list_len"):
        if not isinstance(data, list):
            return "body is not a list"
        if kind == "list_min" and len(data) < check[1]:
            return f"expected at least {check[1]} items, got {len(data)}"
        if kind == "list_len" and len(data) != check[1]:
            return f"expected {check[1]} items, got {len(data)}"
        return None
    if kind == "field":
        actual = value_at(data, check[1])
        shown = "missing" if actual is MISSING else repr(actual)
        return None if actual == check[2] else f"{check[1]} is {shown}, expected {check[2]!r}"
    return f"unknown check {kind}"


def send(api_url: str, api_key: str, test: dict, variables: dict) -> httpx.Response:
    auth = test.get("auth", "valid")
    headers = {}
    if auth == "valid":
        headers["Authorization"] = f"Bearer {api_key}"
    elif auth == "invalid":
        headers["Authorization"] = "Bearer invalid-key"

    body = json.loads(fill(json.dumps(test["body"]), variables)) if "body" in test else None
    with httpx.Client(base_url=api_url, headers=headers, timeout=TIMEOUT_SECONDS) as client:
        return client.request(test["method"], fill(test["path"], variables), json=body)


def run_test(api_url: str, api_key: str, test: dict, variables: dict) -> tuple[bool, int | str, str]:
    """Run one test and return (passed, status shown, note)."""
    try:
        response = send(api_url, api_key, test, variables)
    except httpx.HTTPError as exc:
        return False, "-", f"request failed: {type(exc).__name__}"

    problems = []
    if response.status_code != test["status"]:
        problems.append(f"expected HTTP {test['status']}")

    if test["checks"] or test.get("capture"):
        try:
            data = response.json()
        except ValueError:
            data = None
            problems.append("body is not JSON")
        if data is not None and response.status_code == test["status"]:
            problems += [p for p in (run_check(c, data) for c in test["checks"]) if p]
            for name, path in (test.get("capture") or {}).items():
                found = value_at(data, path)
                if found is MISSING:
                    problems.append(f"could not save {name}")
                else:
                    variables[name] = found
    return not problems, response.status_code, "; ".join(problems)


def main() -> None:
    api_url, api_key = get_credentials()
    variables: dict = {}
    lines = [f"{'#':<4}{'Test':<36}{'Request':<30}{'Expected':<10}{'Actual':<8}Result"]
    failures = 0

    for group, tests in [("Success cases", SUCCESS_TESTS), ("Error cases", ERROR_TESTS)]:
        lines.append(f"\n{group}")
        for number, test in enumerate(tests, start=1):
            passed, status, note = run_test(api_url, api_key, test, variables)
            failures += not passed
            path = re.sub(r"[0-9a-f]{8}-[0-9a-f-]{27}", "<id>", fill(test["path"], variables))
            request = f"{test['method']} /{path}"[:28]
            result = "PASS" if passed else f"FAIL ({note})"
            lines.append(f"{number:<4}{test['name']:<36}{request:<30}{test['status']:<10}{status:<8}{result}")

    total = len(SUCCESS_TESTS) + len(ERROR_TESTS)
    lines.append(f"\n{total - failures} of {total} tests passed")
    print("\n".join(lines))

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text("\n".join(lines) + "\n")
    print(f"Saved to {OUTPUT_FILE.relative_to(Path(__file__).parent)}")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
