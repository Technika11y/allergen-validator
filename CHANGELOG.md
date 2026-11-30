# Changelog

All notable changes to this project are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versioning follows
[Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.2.0-alpha] — 2026-11-30

### Added
- Precautionary allergen labelling (PAL): flags facility cross-contact with no "may contain" advisory.
- `--sarif` output (SARIF 2.1.0). One dish per file, so the dish file is each finding's location.
  Results carry a stable fingerprint so separate findings stay separate alerts; file paths are
  written repo-relative (never an absolute path).

### Security
- **The safety check failed open on a string.** `"ingredients": "peanut"` was read one letter at a
  time, every letter became an "unknown ingredient" warning, and the undeclared peanut passed with
  exit 0. Every list field (`ingredients`, `declared_allergens`, `facility_allergens`,
  `may_contain`) must now be a list of strings, and `regime` must be `US` or `EU` (an unknown regime
  used to fall back to US silently); otherwise the dish is refused with exit 2. Found in the
  2026-11-30 re-audit.

### Fixed
- Unreadable or wrongly shaped dish files exit 2 with a message instead of a traceback.

## [0.1.0-alpha]

### Added
- Initial pre-alpha release. The README status table is the authoritative list of what works,
  what is heuristic, and what is not built.
