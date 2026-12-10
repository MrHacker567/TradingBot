"""Read-only repository inspection."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

from .models import AuditReport, Check, GitActivity


def _exists_safely(root: Path, relative: str) -> bool:
    """Return whether a non-symlink file or directory exists at this path."""
    candidate = root / relative
    return candidate.exists() and not candidate.is_symlink()


def _check(root: Path, key: str, title: str, paths: tuple[str, ...], weight: int,
           recommendation: str, detail: str = "") -> Check:
    found = [name for name in paths if _exists_safely(root, name)]
    if found:
        return Check(key, title, "pass", weight, f"Found: {', '.join(found)}", "Keep this information current.")
    return Check(key, title, "warn", weight, detail or "No expected file was detected.",
                 recommendation)


def _git_activity(root: Path, since_days: int, enabled: bool) -> GitActivity:
    if not enabled:
        return GitActivity(False, since_days=since_days, note="Git inspection disabled.")
    if not (root / ".git").exists():
        return GitActivity(False, since_days=since_days, note="No .git directory found.")
    try:
        result = subprocess.run(
            ["git", "-C", str(root), "log", f"--since={since_days} days ago",
             "--format=%H%x09%an <%ae>"],
            check=False, capture_output=True, text=True, timeout=8,
        )
    except (OSError, subprocess.TimeoutExpired):
        return GitActivity(False, since_days=since_days, note="Git was unavailable or timed out.")
    if result.returncode != 0:
        return GitActivity(False, since_days=since_days, note="Git could not read repository history.")
    lines = [line for line in result.stdout.splitlines() if line.strip()]
    authors = {line.split("\t", 1)[1] for line in lines if "\t" in line}
    return GitActivity(True, len(lines), len(authors), since_days, "Local Git history only.")


def audit_repository(path: str | Path, since_days: int = 365,
                     include_git: bool = True) -> AuditReport:
    """Audit a repository directory without modifying or executing its contents."""
    root = Path(path).expanduser().resolve()
    if not root.exists() or not root.is_dir():
        raise ValueError(f"Not a readable directory: {path}")
    if since_days < 1:
        raise ValueError("since_days must be at least 1")

    checks = [
        _check(root, "readme", "Project overview", ("README.md", "README.rst", "README"),
               10, "Add a README with purpose, installation, and usage."),
        _check(root, "license", "License", ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING"),
               10, "Add a recognized open-source license after choosing terms deliberately."),
        _check(root, "contributing", "Contributor guide", ("CONTRIBUTING.md", "CONTRIBUTING"),
               10, "Document setup, tests, coding conventions, and the contribution workflow."),
        _check(root, "conduct", "Code of conduct", ("CODE_OF_CONDUCT.md",),
               6, "Adopt and publish a community code of conduct."),
        _check(root, "security", "Security policy", ("SECURITY.md",),
               10, "Publish supported versions and a private vulnerability reporting route."),
        _check(root, "changelog", "Release notes", ("CHANGELOG.md", "CHANGES.md", "HISTORY.md"),
               6, "Keep a changelog of user-visible changes."),
        _check(root, "tests", "Automated tests", ("tests", "test"),
               12, "Add automated tests for core behavior and edge cases.",
               "No tests/ or test/ directory was detected."),
        _check(root, "ci", "Continuous integration", (".github/workflows",),
               12, "Add CI that installs the project and runs its test suite.",
               "No .github/workflows directory was detected."),
        _check(root, "dependabot", "Dependency update automation",
               (".github/dependabot.yml", ".github/dependabot.yaml"),
               6, "Configure automated dependency update proposals."),
        _check(root, "issue_templates", "Issue templates",
               (".github/ISSUE_TEMPLATE",),
               5, "Add bug report and feature request templates."),
        _check(root, "pr_template", "Pull request template",
               (".github/PULL_REQUEST_TEMPLATE.md", ".github/pull_request_template.md"),
               5, "Add a pull request checklist for tests and user-facing changes."),
    ]

    metadata = root / "pyproject.toml"
    if _exists_safely(root, "pyproject.toml"):
        checks.append(Check("python_metadata", "Python project metadata", "pass", 8,
                            "Found pyproject.toml.", "Keep package metadata and classifiers accurate."))
    elif _exists_safely(root, "setup.py") or _exists_safely(root, "setup.cfg"):
        checks.append(Check("python_metadata", "Python project metadata", "pass", 8,
                            "Found legacy setuptools metadata.", "Consider consolidating metadata in pyproject.toml."))
    else:
        checks.append(Check("python_metadata", "Python project metadata", "warn", 8,
                            "No pyproject.toml, setup.py, or setup.cfg detected.",
                            "Add pyproject.toml with build, package, and tool configuration."))

    applicable = [item for item in checks if item.status != "info"]
    total_weight = sum(item.weight for item in applicable)
    earned = sum(item.weight for item in applicable if item.status == "pass")
    score = round(100 * earned / total_weight) if total_weight else 0
    git = _git_activity(root, since_days, include_git)
    return AuditReport(str(root), score, tuple(checks), git)


def report_json(report: AuditReport) -> str:
    return json.dumps(report.to_dict(), indent=2, sort_keys=True)


def report_markdown(report: AuditReport) -> str:
    lines = [
        f"# Maintainer Signal audit: `{Path(report.path).name}`", "",
        f"**Overall signal: {report.score}/100**", "",
        "> This score is a repository-practice checklist, not a certification or eligibility decision.", "",
        "| Status | Check | Evidence | Suggested next step |",
        "|---|---|---|---|",
    ]
    for item in report.checks:
        status = {"pass": "PASS", "warn": "WARN", "info": "INFO"}[item.status]
        evidence = item.evidence.replace("|", "\\|")
        recommendation = item.recommendation.replace("|", "\\|")
        lines.append(f"| {status} | {item.title} | {evidence} | {recommendation} |")
    git = report.git_activity
    lines.extend(["", "## Local Git activity", ""])
    if git.available:
        lines.append(f"- Commits in the last {git.since_days} days: **{git.commits}**")
        lines.append(f"- Distinct author identities: **{git.authors}**")
        lines.append(f"- Note: {git.note}")
    else:
        lines.append(f"- Not available: {git.note}")
    lines.extend(["", "## Interpretation", "",
                  "Use this report to identify documentation and maintenance-process gaps. "
                  "Git author identities are not verified people, and local history does not prove "
                  "merged external contributions. Validate any impact or eligibility claims with "
                  "the relevant registry, hosting platform, or project authority.", ""])
    return "\n".join(lines)
