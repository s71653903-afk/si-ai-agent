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


AGENT_TOOL_DESCRIPTIONS = {
    "github_status": "عرض المستودع الحالي وحالته الأساسية في GitHub.",
    "github_issues": "عرض قائمة موجزة بأحدث GitHub Issues للمستودع الحالي.",
    "github_prs": "عرض قائمة موجزة بطلبات الدمج للمستودع الحالي.",
    "github_workflows": "عرض أحدث تشغيلات GitHub Actions للمستودع الحالي.",
    "local_status": "عرض حالة Git المحلية دون تعديل الملفات.",
}

AGENT_TOOL_FUNCTIONS = {
    "github_status": github_status,
    "github_issues": github_issues,
    "github_prs": github_prs,
    "github_workflows": github_workflows,
    "local_status": local_status,
}


def agent_tool_catalog():
    """Return the static, read-only tools that the model is allowed to request."""
    return dict(AGENT_TOOL_DESCRIPTIONS)


def execute_agent_tool(name):
    """Execute one allowlisted read-only tool; arbitrary commands are never accepted."""
    function = AGENT_TOOL_FUNCTIONS.get(name)
    if function is None:
        return False, "Tool is not allowlisted"
    try:
        ok, output = function()
    except Exception:
        return False, "Tool execution failed"
    output = str(output or "")
    if len(output) > 6000:
        output = output[:6000] + "\n[output truncated]"
    return bool(ok), output
