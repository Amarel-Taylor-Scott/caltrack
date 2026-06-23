"""Offline tests for caltrack: parsing, model, analytics, skills, coaching."""

from __future__ import annotations

import tempfile
from pathlib import Path

from caltrack import (Entry, Log, all_skill_progress, est_one_rep_max, parse,
                      parse_line, skill_progress, streaks, summarize)
from caltrack.analytics import exercise_stats

EX = Path(__file__).resolve().parent.parent / "examples" / "workouts.jsonl"
D = "2026-06-20"


def test_parse_sets_reps():
    e = parse_line("3x8 pull-ups", date=D)
    assert (e.sets, e.reps, e.exercise) == (3, 8, "pull-ups")
    assert e.hold_seconds is None


def test_parse_order_independent():
    e = parse_line("pull-ups 3x8", date=D)
    assert (e.sets, e.reps, e.exercise) == (3, 8, "pull-ups")


def test_parse_hold_and_hold_sets():
    e = parse_line("60s plank", date=D)
    assert (e.sets, e.hold_seconds, e.exercise) == (1, 60.0, "plank")
    e2 = parse_line("3x30s l-sit", date=D)
    assert (e2.sets, e2.hold_seconds, e2.exercise) == (3, 30.0, "l-sit")


def test_parse_weight_added_and_assisted():
    e = parse_line("5x5 weighted pull-ups +20", date=D)
    assert (e.sets, e.reps, e.weight) == (5, 5, 20.0)
    e2 = parse_line("3x5 pull-ups -10", date=D)
    assert e2.weight == -10.0


def test_parse_lone_reps():
    e = parse_line("10 push-ups", date=D)
    assert (e.sets, e.reps, e.exercise) == (1, 10, "push-ups")


def test_parse_multiple():
    entries = parse("3x8 pull-ups, 3x10 dips; 60s plank", date=D)
    assert [e.exercise for e in entries] == ["pull-ups", "dips", "plank"]


def test_parse_garbage_returns_none():
    assert parse_line("    ", date=D) is None
    assert parse("12345", date=D) == []


def test_entry_volume_properties():
    e = Entry(date=D, exercise="dips", sets=3, reps=10)
    assert e.rep_volume == 30 and e.hold_volume == 0
    h = Entry(date=D, exercise="plank", sets=2, hold_seconds=45.0)
    assert h.hold_volume == 90.0 and h.rep_volume == 0


def test_log_roundtrip_jsonl():
    log = Log(entries=parse("3x8 pull-ups, 60s plank", date=D))
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "log.jsonl"
        log.save(path)
        reloaded = Log.load(path)
    assert len(reloaded.entries) == 2
    assert reloaded.for_exercise("pull-ups")[0].reps == 8


def test_exercise_stats_and_1rm():
    log = Log.load(EX)
    s = exercise_stats(log, "weighted pull-ups")
    assert s.best_weight == 20.0
    assert s.est_one_rep_max == est_one_rep_max(20.0, 5)   # Epley
    pu = exercise_stats(log, "pull-ups")
    assert pu.best_set_reps == 8 and pu.total_reps == 24


def test_streaks():
    log = Log.load(EX)                       # 2026-06-15..18 consecutive
    st = streaks(log, today="2026-06-18")
    assert st.distinct_days == 4
    assert st.longest_days == 4
    assert st.current_days == 4
    # if "today" is far later, the streak is no longer current
    st2 = streaks(log, today="2026-06-30")
    assert st2.current_days == 0
    assert st2.longest_days == 4


def test_skill_progress_from_log():
    log = Log.load(EX)
    pull = skill_progress(log, "pull-up")
    # log has "weighted pull-ups" -> reaches the "Weighted pull-ups" level
    assert "Weighted" in pull.level_name
    assert pull.level_index >= 4
    assert 0 < pull.percent <= 100


def test_skill_progress_unknown_raises():
    try:
        skill_progress(Log.load(EX), "no-such-skill")
        assert False
    except ValueError:
        pass


def test_all_skill_progress_includes_started_only_when_filtered():
    log = Log.load(EX)
    progs = all_skill_progress(log)
    started = [p for p in progs if p.level_index >= 0]
    skills = {p.skill for p in started}
    assert "pull-up" in skills and "l-sit" in skills and "handstand" in skills


def test_coach_deterministic_summary():
    log = Log.load(EX)
    text = summarize(log, today="2026-06-18")
    assert "day" in text.lower()
    assert isinstance(text, str) and len(text) > 0


def test_coach_model_hook_used():
    log = Log.load(EX)
    captured = {}

    def hook(prompt: str) -> str:
        captured["prompt"] = prompt
        return "CUSTOM COACH OUTPUT"

    out = summarize(log, today="2026-06-18", model_hook=hook)
    assert out == "CUSTOM COACH OUTPUT"
    assert "calisthenics coach" in captured["prompt"]
