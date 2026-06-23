# caltrack

Track your **calisthenics** progress from the command line. Log workouts in natural
shorthand, then see your volume, personal records, training streaks, and where you are on
the classic **skill-progression ladders** (pull-up → … → one-arm; tuck front lever → full;
and so on).

Pure standard library. The analytics core is fully deterministic and offline — and there's
a tiny, optional hook to plug in an **on-device LLM** (a Gemma-family model on your phone,
llama.cpp, Ollama, …) for free-text logging and natural coaching summaries.

```bash
$ caltrack add "3x8 pull-ups, 60s plank, 5x5 weighted dips +20"
logged 2026-06-23: 3x8 pull-ups
logged 2026-06-23: 1x60s plank
logged 2026-06-23: 5x5 weighted dips (+20)

$ caltrack progress
dip            [############--------]  60.0%  Parallel-bar dips  → next: Ring dips
handstand      [###############-----]  75.0%  Freestanding handstand  → next: Handstand push-up
l-sit          [################----]  80.0%  Full L-sit  → next: V-sit
pull-up        [################----]  77.8%  Weighted pull-ups  → next: Archer pull-ups

$ caltrack coach
You've trained on 4 day(s) across 8 logged exercise-sessions. You're on a 4-day streak
(your best is 4). Keep it rolling. ... Furthest skill progression: l-sit — Full L-sit (80%).
Next up: V-sit.
```

## Shorthand you can log

`caltrack add` parses everyday notation — no model needed:

| You type | Means |
|----------|-------|
| `3x8 pull-ups` | 3 sets of 8 reps |
| `pull-ups 3x8` | order doesn't matter |
| `60s plank` | one 60-second hold |
| `3x30s l-sit` | 3 sets of a 30-second hold |
| `5x5 weighted dips +20` | added load of +20 |
| `3x5 pull-ups -10` | assisted by 10 (negative load) |
| `10 push-ups` | a single set of 10 |
| `3x8 pull-ups, 60s plank` | multiple exercises in one line |

Logs are stored as **JSON Lines** at `~/.caltrack.jsonl` (override with `--log` or
`$CALTRACK_LOG`) — a plain, append-only, diffable text file you own.

## Commands

```bash
caltrack add "3x8 pull-ups"        # log a workout (parses shorthand)
caltrack parse "3x8 pull-ups"      # show the parsed JSON without saving
caltrack log --tail 10             # recent entries
caltrack stats [--exercise dips]   # volume, sets, PRs, est. 1RM for weighted work
caltrack streak                    # current / longest training streak
caltrack progress [pull-up]        # skill-ladder status (all skills, or one)
caltrack skills                    # list the built-in ladders
caltrack coach                     # plain-language progress summary
```

## On-device / local LLM hook (optional)

Everything above runs with **no model**. The natural-language enhancements are a single
callable away — the contract is just `str -> str`, so anything works: an on-device model on
a phone, a local `llama.cpp`/Ollama server, or a hosted API if you choose.

```python
from caltrack import Log, summarize

def gemma_on_device(prompt: str) -> str:
    # call your local/on-device model here and return its text
    return my_local_model.generate(prompt)

log = Log.load("~/.caltrack.jsonl")
print(summarize(log, model_hook=gemma_on_device))   # natural, free-form coaching
print(summarize(log))                               # deterministic template, zero deps
```

The library hands the model a compact, structured prompt built from your real stats
(`build_facts()`), so the model summarizes *your* data rather than inventing it. No network
is used unless your hook makes one.

## Library

```python
from caltrack import parse, Log, exercise_stats, skill_progress, streaks

entries = parse("3x8 pull-ups, 60s plank", date="2026-06-23")
log = Log(entries=entries)
exercise_stats(log, "pull-ups").best_set_reps     # 8
skill_progress(log, "pull-up").level_name         # e.g. "Full pull-ups"
streaks(log).longest_days
```

## Notes & limits

- Skill ladders are **conventional defaults** (a sensible progression, matched by keywords
  in your exercise names) — not medical or coaching advice. Edit `caltrack/skills.py` to fit
  your own programming.
- Estimated 1RM uses the Epley formula and is only meaningful for low-rep weighted work.
- The shorthand parser covers common notation; for messy free text, wire in the model hook.

## License

[MIT](LICENSE) © 2026 Amarel Taylor Scott
