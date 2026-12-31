"""Allowlisted HTTP/TLS connectivity diagnostics; never scans arbitrary networks."""
import argparse, json, socket, ssl, time
from urllib.parse import urlparse
from urllib.request import Request, urlopen


def check_url(url: str, allowed_hosts: set[str], timeout: int = 8) -> dict:
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname:
        raise ValueError("Only HTTPS URLs are accepted")
    if parsed.hostname.lower() not in {h.lower() for h in allowed_hosts}:
        raise PermissionError("Host is not in the explicit allowlist")
    started = time.monotonic()
    addresses = sorted({item[4][0] for item in socket.getaddrinfo(parsed.hostname, 443, type=socket.SOCK_STREAM)})
    req = Request(url, headers={"User-Agent": "DW-Network-Diagnostic/1.0"}, method="GET")
    with urlopen(req, timeout=timeout, context=ssl.create_default_context()) as response:
        status = response.status
        content_type = response.headers.get("Content-Type", "")
    return {"host": parsed.hostname, "resolved_addresses": addresses,
            "https_status": status, "content_type": content_type,
            "elapsed_ms": round((time.monotonic() - started) * 1000, 2)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("url")
    p.add_argument("--allow-host", action="append", required=True)
    a = p.parse_args()
    print(json.dumps(check_url(a.url, set(a.allow_host)), indent=2))


if __name__ == "__main__":
    main()
