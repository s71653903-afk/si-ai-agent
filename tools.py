import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run_command(command, cwd=None, timeout=20):
    try:
        result = subprocess.run(
            command,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        output = (result.stdout + result.stderr).strip()
        return result.returncode == 0, output or f"Exit code: {result.returncode}"
    except subprocess.TimeoutExpired:
        return False, "Command timed out"
    except OSError as exc:
        return False, str(exc)


def github_status():
    if not shutil.which("gh"):
        return False, "GitHub CLI (gh) is not installed"
    return run_command(["gh", "repo", "view", "--json", "nameWithOwner,url,isPrivate", "-t", "{{.nameWithOwner}}|{{.url}}|private={{.isPrivate}}"], cwd=ROOT)


def local_status():
    return run_command(["git", "status", "--short", "--branch"], cwd=ROOT)


def github_issues():
    if not shutil.which("gh"):
        return False, "GitHub CLI (gh) is not installed"
    return run_command(["gh", "issue", "list", "--limit", "10"], cwd=ROOT)


def github_prs():
    if not shutil.which("gh"):
        return False, "GitHub CLI (gh) is not installed"
    return run_command(["gh", "pr", "list", "--limit", "10"], cwd=ROOT)


def github_workflows():
    if not shutil.which("gh"):
        return False, "GitHub CLI (gh) is not installed"
    return run_command(["gh", "run", "list", "--limit", "10"], cwd=ROOT)
