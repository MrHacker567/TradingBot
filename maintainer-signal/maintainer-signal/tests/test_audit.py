import json

import pytest

from maintainer_signal.audit import audit_repository, report_json, report_markdown


def test_audit_detects_basics_and_reports_score(tmp_path):
    (tmp_path / "README.md").write_text("# Demo", encoding="utf-8")
    (tmp_path / "LICENSE").write_text("MIT", encoding="utf-8")
    (tmp_path / "pyproject.toml").write_text("[project]\nname='demo'\n", encoding="utf-8")
    (tmp_path / "tests").mkdir()
    report = audit_repository(tmp_path, include_git=False)
    statuses = {check.key: check.status for check in report.checks}
    assert statuses["readme"] == "pass"
    assert statuses["license"] == "pass"
    assert statuses["python_metadata"] == "pass"
    assert statuses["tests"] == "pass"
    assert 0 <= report.score <= 100
    assert report.git_activity.available is False


def test_json_and_markdown_are_serializable(tmp_path):
    (tmp_path / "README.md").write_text("# Demo", encoding="utf-8")
    report = audit_repository(tmp_path, include_git=False)
    data = json.loads(report_json(report))
    assert data["tool"] == "maintainer-signal"
    assert "Overall signal" in report_markdown(report)


def test_invalid_path_raises():
    with pytest.raises(ValueError):
        audit_repository("/definitely/not/a/repository")


def test_invalid_window_raises(tmp_path):
    with pytest.raises(ValueError):
        audit_repository(tmp_path, since_days=0)


def test_symlink_is_not_counted(tmp_path):
    outside = tmp_path.parent / "outside-readme.md"
    outside.write_text("external", encoding="utf-8")
    (tmp_path / "README.md").symlink_to(outside)
    report = audit_repository(tmp_path, include_git=False)
    readme = next(check for check in report.checks if check.key == "readme")
    assert readme.status == "warn"
