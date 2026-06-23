"""Deterministic parser for calisthenics shorthand.

Turns lines like::

    3x8 pull-ups
    5x5 weighted dips +20
    60s plank
    3x30s l-sit
    10 push-ups
    pull-ups 3x8, dips 3x10

into structured :class:`~caltrack.model.Entry` objects — no model required.

This is the zero-dependency fallback. A capable on-device model (see
``caltrack.coach``) can replace or augment it via the ``parser_hook`` mechanism for
free-text logging like "did some pullups, three sets of eight, felt strong".
"""

from __future__ import annotations

import re

from .model import Entry

# sets × hold-seconds, e.g. "3x30s" -> sets=3, hold=30
_HOLD_SETS = re.compile(r"(\d+)\s*[x×*]\s*(\d+(?:\.\d+)?)\s*s(?:ec(?:onds?)?)?\b", re.I)
# sets × reps, e.g. "3x8"
_SETS_REPS = re.compile(r"(\d+)\s*[x×*]\s*(\d+)\b")
# standalone hold, e.g. "60s", "45 sec"
_HOLD = re.compile(r"(\d+(?:\.\d+)?)\s*s(?:ec(?:onds?)?)?\b", re.I)
# explicit reps, e.g. "10 reps" or a leading bare integer
_REPS_WORD = re.compile(r"\b(\d+)\s*reps?\b", re.I)
# added (+) or assisted (-) weight, e.g. "+20", "-10kg"
_WEIGHT = re.compile(r"([+-])\s*(\d+(?:\.\d+)?)\s*(kg|lbs?|)\b", re.I)
_LONE_INT = re.compile(r"\b(\d+)\b")
_CLEAN = re.compile(r"[^a-z0-9\- ]+")


def _normalize_exercise(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"\b(bw|bodyweight|at|@|x)\b", " ", text)
    text = _CLEAN.sub(" ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def parse_line(text: str, *, date: str, bodyweight: float | None = None) -> Entry | None:
    """Parse a single shorthand line into an Entry (or None if no exercise found)."""
    raw = text.strip()
    if not raw:
        return None
    work = raw

    sets = 1
    reps: int | None = None
    hold: float | None = None
    weight: float | None = None

    m = _WEIGHT.search(work)
    if m:
        sign = -1.0 if m.group(1) == "-" else 1.0
        weight = sign * float(m.group(2))
        work = work[:m.start()] + " " + work[m.end():]

    m = _HOLD_SETS.search(work)
    if m:
        sets = int(m.group(1))
        hold = float(m.group(2))
        work = work[:m.start()] + " " + work[m.end():]
    else:
        m = _SETS_REPS.search(work)
        if m:
            sets = int(m.group(1))
            reps = int(m.group(2))
            work = work[:m.start()] + " " + work[m.end():]
        else:
            m = _HOLD.search(work)
            if m:
                hold = float(m.group(1))
                work = work[:m.start()] + " " + work[m.end():]
            else:
                m = _REPS_WORD.search(work)
                if m:
                    reps = int(m.group(1))
                    work = work[:m.start()] + " " + work[m.end():]
                else:
                    m = _LONE_INT.search(work)
                    if m:
                        reps = int(m.group(1))
                        work = work[:m.start()] + " " + work[m.end():]

    exercise = _normalize_exercise(work)
    if not exercise:
        return None
    return Entry(date=date, exercise=exercise, sets=sets, reps=reps,
                 hold_seconds=hold, weight=weight, bodyweight=bodyweight, raw=raw)


def parse(text: str, *, date: str, bodyweight: float | None = None) -> list[Entry]:
    """Parse possibly-multiple exercises separated by commas, semicolons, or newlines."""
    chunks = re.split(r"[,;\n]+", text)
    out = []
    for chunk in chunks:
        entry = parse_line(chunk, date=date, bodyweight=bodyweight)
        if entry:
            out.append(entry)
    return out
