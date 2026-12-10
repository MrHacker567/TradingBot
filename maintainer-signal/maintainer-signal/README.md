# Maintainer Signal

**A local-first, evidence-based maintenance audit for open-source repositories.**

Maintaining a project is more than shipping code. Maintainer Signal scans a repository for practical maintenance signals—project metadata, contributor guidance, security policy, tests, CI, release notes, and Git activity—and produces a transparent report you can use to prioritize improvements.

> This tool does not certify a project, measure its social impact, or determine eligibility for any grant or maintainer program. It reports observable evidence and clearly labels missing or unavailable data.

## Why this exists

Open-source maintainers often carry invisible operational work. A lightweight, repeatable audit can make repository health easier to understand, improve contributor onboarding, and document maintenance practices without sending source code to a third party.

## Features

- **Local-first:** scans files on disk; no account or API token required.
- **Actionable checks:** README, license, package metadata, tests, CI, changelog, contribution guide, code of conduct, security policy, and dependency update automation.
- **Git evidence:** when Git is available, summarizes recent commit activity and distinct authors over a configurable window.
- **Transparent scoring:** each check has a weight, status, evidence, and suggested next action. The score is a prioritization aid, not a quality ranking.
- **Portable reports:** Markdown and JSON output for issues, grant applications, internal reviews, and project planning.
- **Safe by default:** does not execute project code, install dependencies, or modify the target repository.

## Quick start

Requires Python 3.10+.

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -e ".[dev]"

maintainer-signal audit . --format markdown
maintainer-signal audit . --format json --output audit.json
```

You can also run without installing:

```bash
PYTHONPATH=src python -m maintainer_signal audit .
```

## Example output

```text
Maintainer Signal — ./my-project
Overall signal: 72/100 (11 checks)

PASS  README.md                         Project purpose and usage are documented.
PASS  LICENSE                           A license file is present.
WARN  CONTRIBUTING.md                   Add clear instructions for first-time contributors.
PASS  Tests                             A tests directory or test configuration is present.
...
```

The exact score depends on the repository being scanned. A missing check is not proof that a project is unhealthy; it means the scanner did not find the expected evidence.

## What is checked?

| Area | Evidence | Typical next step |
|---|---|---|
| Project basics | README, license, package metadata | Explain purpose, install steps, and reuse terms |
| Contributor experience | CONTRIBUTING, CODE_OF_CONDUCT, issue/PR templates | Make participation predictable and welcoming |
| Reliability | tests, CI workflow | Run tests automatically on supported Python versions |
| Security | SECURITY policy, dependency update workflow | Publish a disclosure route and keep dependencies current |
| Release hygiene | changelog, version metadata | Document user-visible changes |
| Maintenance activity | Git commits and distinct authors in the selected window | Review activity and share maintenance responsibilities |

## CLI

```text
maintainer-signal audit PATH [--format markdown|json] [--output FILE]
                           [--since-days N] [--no-git]
```

- `PATH`: repository directory to inspect.
- `--format`: output format; defaults to `markdown`.
- `--output`: write the report to a file; otherwise print to stdout.
- `--since-days`: Git activity window; defaults to 365 days.
- `--no-git`: skip Git subprocess checks.

Exit codes: `0` audit completed, `2` invalid input or unreadable path.

## Scoring

Checks are weighted and reported individually. `PASS` means evidence was found, `WARN` means a recommended practice was not detected, and `INFO` means the check is informational or could not be evaluated. The score is the weighted share of passing checks; informational checks are excluded.

The scanner intentionally avoids inferring:
- package downloads, reverse dependencies, or ecosystem reach;
- whether a person is an official committer or foundation maintainer;
- whether contributions were merged by a project's maintainers;
- security quality from the mere presence of a policy;
- eligibility for any program.

Those claims require authoritative external data and human verification.

## Privacy and safety

- All file inspection is read-only.
- Git metadata is read using `git log`; no network calls are made.
- The tool does not upload files or telemetry.
- It does not import or execute the target project's Python modules.
- Symlinks are not followed when checking expected files.

## Development

```bash
python -m pip install -e ".[dev]"
pytest
ruff check .
ruff format --check .
```

See [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md), and [docs/ROADMAP.md](docs/ROADMAP.md).

## Roadmap

Good first contributions include adding checks with clear evidence, improving platform compatibility, and expanding report formats. See [good first issue ideas](docs/ROADMAP.md).

## License

MIT. See [LICENSE](LICENSE).
