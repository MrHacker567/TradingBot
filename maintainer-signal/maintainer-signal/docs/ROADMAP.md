# Roadmap and contribution ideas

The roadmap is a set of candidate directions, not a promise or a claim that work is underway.

## Near term

- Add fixtures covering Windows paths and unusual repository layouts.
- Improve symlink and permission-error reporting across platforms.
- Add a machine-readable check registry so community checks are easier to maintain.
- Add SARIF output only if findings can be mapped to a stable, documented schema.
- Document score changes and preserve report schema compatibility.

## Later, with community input

- Optional GitHub API integration for merged PR and contributor evidence, with explicit token scopes and rate-limit handling.
- Optional package-registry integrations for download and reverse-dependency signals.
- Baseline comparison between report snapshots.
- Plugin interface for organization-specific checks.

## Good first issues

1. Add tests for README filename variants.
2. Add a check for `py.typed` in typed Python libraries.
3. Add a documentation check for supported Python versions.
4. Improve actionable error messages for unreadable directories.
5. Add a sample JSON report to the documentation.

## Project principles

- Evidence before inference.
- Local-first and privacy-preserving defaults.
- No ranking maintainers or projects.
- No fabricated activity, download, or dependency metrics.
- Accessibility and contributor clarity matter as much as code volume.
