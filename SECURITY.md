# Security Policy

`caltrack` stores your workout log as a local JSON Lines file and makes **no network
calls**. The only way a network request happens is if *you* provide a `model_hook` that
calls a remote service — the built-in deterministic path is fully offline.

- Your log may contain personal health/fitness data; it lives wherever you point `--log`
  / `$CALTRACK_LOG` (default `~/.caltrack.jsonl`). Protect that file as you see fit.

## Reporting

Use [GitHub's private report form](https://github.com/Amarel-Taylor-Scott/caltrack/security/advisories/new) for any security concern rather than opening a public
issue.
