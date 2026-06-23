# Contributing

Thanks for helping improve **caltrack**!

## Dev setup

```bash
pip install -e ".[dev]"
pytest -q                    # fully offline
```

## Where things live

- **Data model + JSONL persistence** -> `caltrack/model.py`
- **Shorthand parser** -> `caltrack/parse.py`
- **Analytics (volume, PRs, streaks, ladders)** -> `caltrack/analytics.py`
- **Skill-progression ladders (data)** -> `caltrack/skills.py`
- **Coaching summaries + model hook** -> `caltrack/coach.py`
- **CLI** -> `caltrack/cli.py`

Keep the **core dependency-free** (stdlib only). Any LLM use stays behind the optional
`model_hook` contract (`str -> str`); the deterministic path must always work with no model
and no network.

## Adding a skill ladder

Add an ordered `Ladder` of `Level`s to `LADDERS` in `skills.py`, each level with the
keywords that should match it in a logged exercise name, then add a `skill_progress` test.

## Reporting issues

Use the issue templates. For anything security-sensitive, see [SECURITY.md](SECURITY.md).
