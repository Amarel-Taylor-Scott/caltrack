"""Built-in calisthenics skill-progression ladders.

Each ladder is an ordered list of levels from easiest to hardest. A level is
considered *reached* when the log contains an exercise whose name contains one of
the level's keywords. These are conventional progressions and are meant as a sane
default — override or extend them for your own programming.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Level:
    name: str
    keywords: tuple[str, ...]


@dataclass(frozen=True)
class Ladder:
    skill: str
    levels: tuple[Level, ...]


LADDERS: dict[str, Ladder] = {
    "pull-up": Ladder("pull-up", (
        Level("Dead hang", ("dead hang", "hang")),
        Level("Scapular pulls", ("scapular", "scap pull")),
        Level("Negative pull-ups", ("negative pull",)),
        Level("Band-assisted pull-ups", ("assisted pull", "band pull")),
        Level("Full pull-ups", ("pull-up", "pull up", "pullup", "pull-ups", "pullups")),
        Level("L-sit pull-ups", ("l-sit pull", "l sit pull")),
        Level("Weighted pull-ups", ("weighted pull",)),
        Level("Archer pull-ups", ("archer pull",)),
        Level("One-arm pull-up", ("one-arm pull", "one arm pull", "oap")),
    )),
    "dip": Ladder("dip", (
        Level("Bench dips", ("bench dip",)),
        Level("Band-assisted dips", ("assisted dip", "band dip")),
        Level("Parallel-bar dips", ("dip", "dips")),
        Level("Ring dips", ("ring dip",)),
        Level("Weighted dips", ("weighted dip",)),
    )),
    "push-up": Ladder("push-up", (
        Level("Incline push-ups", ("incline push",)),
        Level("Knee push-ups", ("knee push",)),
        Level("Full push-ups", ("push-up", "push up", "pushup", "push-ups", "pushups")),
        Level("Diamond push-ups", ("diamond push",)),
        Level("Archer push-ups", ("archer push",)),
        Level("Pseudo-planche push-ups", ("pseudo planche", "pseudo-planche", "ppp")),
        Level("One-arm push-up", ("one-arm push", "one arm push")),
    )),
    "l-sit": Ladder("l-sit", (
        Level("Foot-supported L-sit", ("foot supported", "tuck hold")),
        Level("Tuck L-sit", ("tuck l-sit", "tuck l sit")),
        Level("One-leg L-sit", ("one-leg l", "one leg l")),
        Level("Full L-sit", ("l-sit", "l sit", "lsit")),
        Level("V-sit", ("v-sit", "v sit", "vsit")),
    )),
    "front-lever": Ladder("front-lever", (
        Level("Tuck front lever", ("tuck front lever", "tuck fl")),
        Level("Advanced tuck front lever", ("adv tuck front", "advanced tuck front")),
        Level("Straddle front lever", ("straddle front lever", "straddle fl")),
        Level("Full front lever", ("front lever", "front-lever", "fl")),
    )),
    "handstand": Ladder("handstand", (
        Level("Wall plank / pike hold", ("wall plank", "pike hold")),
        Level("Chest-to-wall handstand", ("chest to wall", "chest-to-wall")),
        Level("Freestanding handstand", ("handstand", "hs hold", "freestanding")),
        Level("Handstand push-up", ("handstand push", "hspu")),
    )),
    "pistol-squat": Ladder("pistol-squat", (
        Level("Bodyweight squat", ("squat", "air squat")),
        Level("Bulgarian split squat", ("bulgarian", "split squat")),
        Level("Assisted pistol", ("assisted pistol",)),
        Level("Pistol squat", ("pistol",)),
        Level("Shrimp squat", ("shrimp",)),
    )),
}


def reached_level(ladder: Ladder, exercise_names: list[str]) -> int:
    """Return the index of the highest ladder level reached, or -1 if none."""
    names = [n.lower() for n in exercise_names]
    highest = -1
    for i, level in enumerate(ladder.levels):
        for kw in level.keywords:
            if any(kw in n for n in names):
                highest = max(highest, i)
                break
    return highest
