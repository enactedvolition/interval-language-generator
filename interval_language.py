"""
Interval Language Core
Notes are relations, not MIDI numbers.
All reasoning happens in pure intervals and simultaneous relations.
"""

from dataclasses import dataclass, field
from typing import List, Tuple, Optional, Dict
import math


# 19edo fundamental constants
EDO = 19
CENTS_PER_STEP = 1200 / EDO  # ≈ 63.1579


@dataclass(frozen=True)
class Interval:
    """A pure interval expressed in 19edo steps + optional just ratio label."""
    steps: int                    # signed 19edo steps
    ratio: Optional[Tuple[int, int]] = None  # optional just approximation (num, den)

    def cents(self) -> float:
        return self.steps * CENTS_PER_STEP

    def invert(self) -> "Interval":
        return Interval(-self.steps)

    def __add__(self, other: "Interval") -> "Interval":
        return Interval(self.steps + other.steps)

    def __sub__(self, other: "Interval") -> "Interval":
        return Interval(self.steps - other.steps)

    def abs(self) -> "Interval":
        return Interval(abs(self.steps))

    def is_perfect(self) -> bool:
        # 19edo perfect unisons/octaves = 0 or ±19
        # fifths ≈ 11 steps, fourths ≈ 8 steps
        s = abs(self.steps) % EDO
        return s in (0, 8, 11)

    def is_imperfect(self) -> bool:
        # thirds and sixths in 19edo
        s = abs(self.steps) % EDO
        return s in (5, 6, 13, 14)  # m3, M3, m6, M6 approx

    def is_dissonant(self) -> bool:
        s = abs(self.steps) % EDO
        # seconds, sevenths, tritones etc.
        return s in (1, 2, 3, 4, 7, 9, 10, 12, 15, 16, 17, 18)

    def quality_label(self) -> str:
        s = abs(self.steps) % EDO
        names = {
            0: "P1/P8",
            1: "m2",
            2: "M2",
            3: "A2/m3",
            4: "M3?",
            5: "m3",
            6: "M3",
            7: "A3/d4",
            8: "P4",
            9: "A4/d5",
            10: "A4/d5",
            11: "P5",
            12: "A5/m6",
            13: "m6",
            14: "M6",
            15: "m7",
            16: "M7",
            17: "A7/m8",
            18: "M7?/d8",
        }
        return names.get(s, f"{s} steps")


@dataclass
class Relation:
    """Simultaneous or successive relation between two voices."""
    interval: Interval
    kind: str  # "harmonic" or "melodic"
    from_voice: int
    to_voice: int
    position: int  # time index


@dataclass
class Decision:
    """Complete justification for one note choice."""
    position: int
    voice: int
    chosen_interval: Interval          # relative to previous note or cantus
    candidates: List[Tuple[Interval, float]]  # (interval, score)
    reason: str
    barbell_safe_score: float
    barbell_extreme_score: float
    total_score: float


@dataclass
class VoiceState:
    pitches: List[int] = field(default_factory=list)  # cumulative 19edo steps from origin
    last_interval: Optional[Interval] = None


class IntervalLanguage:
    """
    The reasoning substrate.
    Everything is intervals and relations.
    Absolute pitch only appears at render time.
    """

    def __init__(self, origin_hz: float = 220.0):
        self.origin_hz = origin_hz
        self.voices: List[VoiceState] = []
        self.decisions: List[Decision] = []
        self.relations: List[Relation] = []

    def frequency(self, steps_from_origin: int) -> float:
        return self.origin_hz * (2 ** (steps_from_origin / EDO))

    def steps_to_interval(self, steps: int) -> Interval:
        return Interval(steps)

    def add_voice(self) -> int:
        self.voices.append(VoiceState())
        return len(self.voices) - 1

    def current_pitch(self, voice: int) -> int:
        if not self.voices[voice].pitches:
            return 0
        return self.voices[voice].pitches[-1]

    def propose_melodic_candidates(self, voice: int, max_leap: int = 11) -> List[Interval]:
        """Generate possible next melodic intervals (the language vocabulary)."""
        candidates = []
        for s in range(-max_leap, max_leap + 1):
            if s == 0:
                continue  # no repeated notes for now (can be relaxed)
            candidates.append(Interval(s))
        return candidates

    def harmonic_interval(self, v1: int, v2: int) -> Interval:
        p1 = self.current_pitch(v1)
        p2 = self.current_pitch(v2)
        return Interval(p2 - p1)
