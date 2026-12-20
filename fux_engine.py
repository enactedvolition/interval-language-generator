"""
Fux Species Counterpoint in pure Interval Language.
Species 1. Reasoning happens in intervals and relations only.
Absolute step numbers are just the current position in the language.
"""

from typing import List, Tuple, Optional
from interval_language import (
    Interval, Relation, Decision, IntervalLanguage, EDO
)


class FuxSpecies1:
    def __init__(self, lang: IntervalLanguage):
        self.lang = lang
        # Barbell (rigid)
        self.w_safe = 0.75
        self.w_extreme = 0.25

    def is_consonant(self, iv: Interval) -> bool:
        return iv.is_perfect() or iv.is_imperfect()

    def is_legal_harmonic(self, iv: Interval) -> bool:
        """Species 1: only consonances."""
        return self.is_consonant(iv)

    def is_legal_melodic(self, iv: Interval) -> bool:
        s = abs(iv.steps)
        if s == 0:
            return False          # no immediate repeats
        if s > 12:
            return False          # keep leaps manageable
        return True

    def parallel_perfect(self, prev: Optional[Interval], curr: Interval) -> bool:
        if prev is None:
            return False
        if not (prev.is_perfect() and curr.is_perfect()):
            return False
        # same size class
        return (abs(prev.steps) % EDO) == (abs(curr.steps) % EDO)

    def score(
        self,
        melodic: Interval,
        harmonic: Interval,
        prev_harmonic: Optional[Interval],
        is_first: bool,
        is_last: bool,
        prefer_above: bool = True
    ) -> Tuple[float, float, float, str]:
        """Barbell score. Returns safe, extreme, total, reason."""
        reasons = []

        # Hard filters (safe pole gate)
        if not self.is_legal_harmonic(harmonic):
            return -999, -999, -999, "dissonance (illegal in species 1)"
        if not self.is_legal_melodic(melodic) and not is_first:
            return -999, -999, -999, "illegal melodic interval"
        if self.parallel_perfect(prev_harmonic, harmonic):
            return -999, -999, -999, "parallel perfects"

        safe = 8.0
        extreme = 0.0

        # --- Safe pole ---
        if is_first or is_last:
            if harmonic.is_perfect():
                safe += 5.0
                reasons.append("perfect consonance at boundary")
            else:
                safe += 2.0
                reasons.append("imperfect at boundary")
        else:
            if harmonic.is_imperfect():
                safe += 3.0
                reasons.append("imperfect consonance")
            else:
                safe += 1.5
                reasons.append("perfect consonance (interior)")

        # Prefer counterpoint above cantus
        if prefer_above and harmonic.steps < 0:
            safe -= 2.5
            reasons.append("below cantus (mild penalty)")
        elif prefer_above and harmonic.steps > 0:
            safe += 1.5

        # --- Extreme pole (starve the mean) ---
        hs = abs(harmonic.steps) % EDO

        # 19edo characteristic thirds / sixths
        if hs in (5, 6):          # m3 / M3
            extreme += 7.0
            reasons.append("19edo third (near-just)")
        elif hs in (13, 14):      # m6 / M6
            extreme += 6.0
            reasons.append("19edo sixth")

        # Melodic extremity
        ms = abs(melodic.steps)
        if 6 <= ms <= 11:
            extreme += 4.0
            reasons.append("expressive leap")
        elif ms >= 4:
            extreme += 1.5
            reasons.append("avoids pure stepwise mean")

        # Slight preference for contrary-ish motion is left for later expansion

        total = self.w_safe * safe + self.w_extreme * extreme
        reason = "; ".join(reasons) if reasons else "legal"
        return safe, extreme, total, reason

    def generate_counterpoint(self, cantus: List[int]) -> List[Decision]:
        """
        cantus = list of cumulative 19edo steps.
        Returns full decision log.
        """
        # Ensure cantus is voice 0
        if not self.lang.voices:
            self.lang.add_voice()
        self.lang.voices[0].pitches = list(cantus)

        v = self.lang.add_voice()          # counterpoint voice
        decisions: List[Decision] = []
        prev_harm: Optional[Interval] = None

        for i, c_pitch in enumerate(cantus):
            is_first = (i == 0)
            is_last = (i == len(cantus) - 1)

            candidates = []

            if is_first:
                # Choose starting harmonic interval relative to cantus
                for s in range(1, 13):          # prefer above
                    h = Interval(s)
                    safe, ext, tot, reason = self.score(
                        Interval(0), h, None, True, False
                    )
                    if tot > -100:
                        candidates.append((h, safe, ext, tot, reason, Interval(0)))
                # also allow a fifth below as emergency
                h = Interval(-11)
                safe, ext, tot, reason = self.score(
                    Interval(0), h, None, True, False
                )
                if tot > -100:
                    candidates.append((h, safe, ext, tot, reason, Interval(0)))
            else:
                prev_p = self.lang.current_pitch(v)
                for ms in range(-12, 13):
                    if ms == 0:
                        continue
                    m = Interval(ms)
                    new_p = prev_p + ms
                    h = Interval(new_p - c_pitch)
                    safe, ext, tot, reason = self.score(
                        m, h, prev_harm, False, is_last
                    )
                    if tot > -100:
                        candidates.append((h, safe, ext, tot, reason, m))

            if not candidates:
                # Absolute fallback
                h = Interval(11)
                candidates.append((h, 5.0, 0.0, 3.75, "fallback P5", Interval(0)))

            candidates.sort(key=lambda x: x[3], reverse=True)
            best = candidates[0]
            chosen_h, safe_s, ext_s, tot, reason, chosen_m = best

            # Apply
            if is_first:
                new_pitch = c_pitch + chosen_h.steps
            else:
                new_pitch = self.lang.current_pitch(v) + chosen_m.steps
            self.lang.voices[v].pitches.append(new_pitch)

            decision = Decision(
                position=i,
                voice=v,
                chosen_interval=chosen_h if is_first else chosen_m,
                candidates=[(c[0], c[3]) for c in candidates[:6]],
                reason=reason,
                barbell_safe_score=safe_s,
                barbell_extreme_score=ext_s,
                total_score=tot
            )
            decisions.append(decision)
            self.lang.decisions.append(decision)

            prev_harm = chosen_h
            self.lang.relations.append(Relation(
                interval=chosen_h,
                kind="harmonic",
                from_voice=0,
                to_voice=v,
                position=i
            ))

        return decisions
