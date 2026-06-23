"""Coaching summaries — deterministic by default, on-device-LLM-augmentable.

`summarize()` produces a plain-language progress summary with **no model**: it reads
the analytics and fills a template. If you have a capable model running locally — an
on-device LLM such as a Gemma-family model on a phone, llama.cpp, Ollama, or any
callable — pass it as ``model_hook`` to get a natural, free-form summary instead.

The hook contract is intentionally tiny so it works with anything::

    def model_hook(prompt: str) -> str:
        ...   # call your on-device / local model, return its text

No network is used unless *your* hook makes one. With no hook, everything here runs
fully offline and deterministically.
"""

from __future__ import annotations

from typing import Callable

from .analytics import all_skill_progress, all_stats, streaks
from .model import Log

ModelHook = Callable[[str], str]


def _fmt_seconds(s: float) -> str:
    return f"{s:.0f}s" if s < 60 else f"{s/60:.1f}m"


def build_facts(log: Log, *, today: str | None = None) -> dict:
    """Structured, model-agnostic facts about the log (the basis for any summary)."""
    st = streaks(log, today=today)
    stats = all_stats(log)
    skills = [sp for sp in all_skill_progress(log) if sp.level_index >= 0]
    prs = []
    for s in stats:
        if s.best_set_reps:
            prs.append(f"{s.exercise}: best set {s.best_set_reps} reps")
        if s.best_hold_seconds:
            prs.append(f"{s.exercise}: longest hold {_fmt_seconds(s.best_hold_seconds)}")
        if s.best_weight:
            prs.append(f"{s.exercise}: top added load +{s.best_weight:g}")
    return {
        "distinct_days": st.distinct_days,
        "total_sessions": st.total_sessions,
        "current_streak": st.current_days,
        "longest_streak": st.longest_days,
        "exercises": [s.exercise for s in stats],
        "personal_records": prs,
        "skills": [
            {"skill": sp.skill, "level": sp.level_name,
             "percent": sp.percent, "next": sp.next_level}
            for sp in skills
        ],
    }


def summarize(log: Log, *, today: str | None = None,
              model_hook: ModelHook | None = None) -> str:
    facts = build_facts(log, today=today)
    if model_hook is not None:
        return model_hook(_coach_prompt(facts)).strip()
    return _template_summary(facts)


def _coach_prompt(facts: dict) -> str:
    lines = [
        "You are a concise calisthenics coach. Given these training facts, write a short,",
        "encouraging progress summary (3-5 sentences) and suggest one next focus.",
        "",
        f"Distinct training days: {facts['distinct_days']}",
        f"Current streak: {facts['current_streak']} day(s); longest: {facts['longest_streak']}",
        f"Exercises: {', '.join(facts['exercises']) or 'none'}",
        "Personal records:",
    ]
    lines += [f"  - {pr}" for pr in facts["personal_records"]] or ["  - none yet"]
    lines.append("Skill levels:")
    skill_lines = [
        f"  - {s['skill']}: {s['level']} ({s['percent']}%), next: {s['next'] or 'maxed'}"
        for s in facts["skills"]
    ]
    lines += skill_lines or ["  - none tracked yet"]
    return "\n".join(lines)


def _template_summary(facts: dict) -> str:
    out = []
    out.append(f"You've trained on {facts['distinct_days']} day(s) across "
               f"{facts['total_sessions']} logged exercise-sessions.")
    if facts["current_streak"] >= 2:
        out.append(f"You're on a {facts['current_streak']}-day streak "
                   f"(your best is {facts['longest_streak']}). Keep it rolling.")
    elif facts["longest_streak"] >= 2:
        out.append(f"Your longest streak so far is {facts['longest_streak']} days — "
                   f"aim to beat it.")
    if facts["personal_records"]:
        out.append("Personal records: " + "; ".join(facts["personal_records"]) + ".")
    if facts["skills"]:
        best = max(facts["skills"], key=lambda s: s["percent"])
        nxt = f" Next up: {best['next']}." if best["next"] else " You've maxed this ladder!"
        out.append(f"Furthest skill progression: {best['skill']} — {best['level']} "
                   f"({best['percent']}%).{nxt}")
    return " ".join(out)
