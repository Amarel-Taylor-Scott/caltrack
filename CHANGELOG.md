# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-06-23

### Added
- Shorthand workout parser (`3x8 pull-ups`, `60s plank`, `3x30s l-sit`, `5x5 dips +20`,
  multiple exercises per line) → structured `Entry` objects; JSONL persistence.
- Analytics: per-exercise volume, personal records, estimated 1RM (Epley), training
  streaks, and built-in skill-progression ladders (pull-up, dip, push-up, l-sit,
  front-lever, handstand, pistol-squat).
- `caltrack` CLI: `add`, `parse`, `log`, `stats`, `streak`, `progress`, `skills`, `coach`.
- Deterministic coaching summary, plus an optional on-device / local-LLM `model_hook`
  (`str -> str`) for natural-language summaries — no network unless your hook makes one.
- Pure-standard-library implementation, offline test suite, and CI on Python 3.10–3.12.

[0.1.0]: https://github.com/Amarel-Taylor-Scott/caltrack/releases/tag/v0.1.0
