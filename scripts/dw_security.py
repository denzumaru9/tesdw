"""Defensive Bandit static analysis for an explicitly selected local code path."""
import argparse, json, shutil, subprocess
from pathlib import Path


def scan(target: str) -> dict:
    path = Path(target).resolve()
    if not path.exists():
        raise FileNotFoundError(path)
    executable = shutil.which("bandit")
    if not executable:
        raise RuntimeError("Install Bandit: pip install bandit")
    result = subprocess.run([executable, "-r", str(path), "-f", "json"],
        capture_output=True, text=True, timeout=120, check=False)
    try:
        report = json.loads(result.stdout or "{}")
    except json.JSONDecodeError:
        report = {"raw_output": result.stdout, "stderr": result.stderr}
    return {"target": str(path), "exit_code": result.returncode,
            "results": report.get("results", []),
            "metrics": report.get("metrics", {}),
            "scope": "defensive static analysis only; no exploit execution"}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("path")
    a = p.parse_args()
    print(json.dumps(scan(a.path), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
