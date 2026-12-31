"""Minimal user-authorized social API client; requires an official API endpoint."""
import argparse, json, os
from urllib.parse import urlparse
from urllib.request import Request, urlopen


def request_api(url: str, allowed_hosts: set[str], method: str = "GET",
                payload: dict | None = None, confirm_publish: bool = False) -> dict:
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname:
        raise ValueError("Only HTTPS API endpoints are accepted")
    if parsed.hostname.lower() not in {h.lower() for h in allowed_hosts}:
        raise PermissionError("API host is not explicitly allowlisted")
    if method not in {"GET", "POST"}:
        raise ValueError("Only GET and POST are supported")
    if method == "POST" and not confirm_publish:
        raise PermissionError("Publishing requires explicit --confirm-publish")
    token = os.environ.get("DW_SOCIAL_API_TOKEN")
    if not token:
        raise RuntimeError("DW_SOCIAL_API_TOKEN is not configured")
    data = json.dumps(payload).encode() if payload is not None else None
    req = Request(url, data=data, method=method, headers={
        "Authorization": f"Bearer {token}", "Accept": "application/json",
        "Content-Type": "application/json"})
    with urlopen(req, timeout=15) as response:
        raw = response.read(1_000_000).decode("utf-8", errors="replace")
        try:
            body = json.loads(raw)
        except json.JSONDecodeError:
            body = {"text": raw}
        return {"status": response.status, "body": body}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("url")
    p.add_argument("--allow-host", action="append", required=True)
    p.add_argument("--method", choices=("GET", "POST"), default="GET")
    p.add_argument("--json", dest="payload", default="{}")
    p.add_argument("--confirm-publish", action="store_true")
    a = p.parse_args()
    print(json.dumps(request_api(a.url, set(a.allow_host), a.method,
        json.loads(a.payload), a.confirm_publish), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
