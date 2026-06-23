"""caltrack — a calisthenics progress tracker with a pluggable on-device-LLM hook."""

from __future__ import annotations

from .__version__ import __version__
from .analytics import (ExerciseStats, SkillProgress, all_skill_progress,
                        all_stats, est_one_rep_max, exercise_stats,
                        skill_progress, streaks)
from .coach import build_facts, summarize
from .model import Entry, Log
from .parse import parse, parse_line
from .skills import LADDERS

__all__ = [
    "__version__", "Entry", "Log", "parse", "parse_line",
    "exercise_stats", "all_stats", "streaks", "skill_progress",
    "all_skill_progress", "est_one_rep_max", "ExerciseStats", "SkillProgress",
    "summarize", "build_facts", "LADDERS",
]
