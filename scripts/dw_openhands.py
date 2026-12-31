"""Bounded OpenHands CLI launcher for a disposable workspace.

The OpenHands CLI interface changes between releases. This adapter deliberately
requires the installed CLI's documented arguments to be supplied explicitly;
it never invokes a shell and refuses workspaces outside DW_SANDBOX_ROOT.
"""
import argparse, os, shlex, subprocess
from pathlib import Path


def run_task(workspace: str, task: str, command_template: str, timeout: int = 900) -> dict:
    root = Path(os.environ.get("DW_SANDBOX_ROOT", "")).resolve()
    work = Path(workspace).resolve()
    if not os.environ.get("DW_SANDBOX_ROOT"):
        raise RuntimeError("Set DW_SANDBOX_ROOT to a disposable workspace root")
    if root not in work.parents and work != root:
        raise PermissionError("Workspace must be inside DW_SANDBOX_ROOT")
    if not work.is_dir():
        raise NotADirectoryError(work)
    if not task.strip():
        raise ValueError("task must not be empty")
    if "{task}" not in command_template or "{workspace}" not in command_template:
        raise ValueError("command template must contain {task} and {workspace}")
    argv = [part.replace("{task}", task).replace("{workspace}", str(work))
            for part in shlex.split(command_template)]
    result = subprocess.run(argv, cwd=work, capture_output=True, text=True,
                            timeout=timeout, check=False, shell=False)
    return {"returncode": result.returncode, "stdout": result.stdout[-12000:],
            "stderr": result.stderr[-12000:], "workspace": str(work),
            "shell": False, "timeout_seconds": timeout}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--workspace", required=True)
    p.add_argument("--task", required=True)
    p.add_argument("--command-template", required=True,
        help='Installed-version-specific argv template, e.g. "openhands --headless --task {task}"')
    p.add_argument("--timeout", type=int, default=900)
    a = p.parse_args()
    print(run_task(a.workspace, a.task, a.command_template, a.timeout))


if __name__ == "__main__":
    main()
