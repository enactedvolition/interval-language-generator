"""
Deterministic Interval-Language Generator
19edo + Fux Species 1 + barbell extremes + full note-level justification.
Reasoning stays in intervals. MIDI-style numbers are only final coordinates.
"""

from typing import List, Dict
from interval_language import IntervalLanguage, EDO
from fux_engine import FuxSpecies1
import json


def make_cantus(length: int = 8) -> List[int]:
    """
    Simple arch-shaped cantus using a 19edo diatonic subset.
    Steps are cumulative from origin.
    """
    # 19edo "major" degrees (approx): 0 3 6 8 11 14 17 19
    degrees = [0, 3, 6, 8, 11, 14, 17]
    cantus = []
    pos = 0
    for i in range(length):
        cantus.append(degrees[pos])
        if i < length // 2:
            pos = min(pos + 1, len(degrees) - 1)
        else:
            pos = max(pos - 1, 0)
    # make cumulative relative motion milder
    return cantus


def generate(length: int = 8, origin_hz: float = 220.0) -> Dict:
    lang = IntervalLanguage(origin_hz=origin_hz)
    engine = FuxSpecies1(lang)

    cantus = make_cantus(length)
    decisions = engine.generate_counterpoint(cantus)

    result = {
        "tuning": "19edo",
        "origin_hz": origin_hz,
        "cantus_steps": cantus,
        "counterpoint_steps": lang.voices[1].pitches if len(lang.voices) > 1 else [],
        "harmonic_intervals": [],
        "decisions": [],
        "justification_text": []
    }

    for i, d in enumerate(decisions):
        # Recover the actual harmonic interval used
        c_pitch = cantus[i]
        cp_pitch = result["counterpoint_steps"][i]
        harm_steps = cp_pitch - c_pitch
        from interval_language import Interval
        harm = Interval(harm_steps)

        result["harmonic_intervals"].append({
            "steps": harm_steps,
            "label": harm.quality_label()
        })

        entry = {
            "position": d.position,
            "melodic_or_starting": {
                "steps": d.chosen_interval.steps,
                "label": d.chosen_interval.quality_label()
            },
            "harmonic": {
                "steps": harm_steps,
                "label": harm.quality_label()
            },
            "safe_score": round(d.barbell_safe_score, 2),
            "extreme_score": round(d.barbell_extreme_score, 2),
            "total_score": round(d.total_score, 2),
            "reason": d.reason,
            "top_candidates": [
                {"steps": c[0].steps, "label": c[0].quality_label(), "score": round(c[1], 2)}
                for c in d.candidates[:5]
            ]
        }
        result["decisions"].append(entry)

        text = (
            f"t={d.position} | harmonic {harm.quality_label()} ({harm_steps:+d}) | "
            f"safe={d.barbell_safe_score:.1f} extreme={d.barbell_extreme_score:.1f} | "
            f"{d.reason}"
        )
        result["justification_text"].append(text)

    return result


def frequencies(steps: List[int], origin_hz: float) -> List[float]:
    return [round(origin_hz * (2 ** (s / EDO)), 2) for s in steps]


def print_report(result: Dict):
    print("=== Interval-Language Generator (19edo · Fux S1 · Barbell) ===\n")
    print(f"Origin: {result['origin_hz']} Hz")
    print(f"Cantus steps:       {result['cantus_steps']}")
    print(f"Counterpoint steps: {result['counterpoint_steps']}")
    print()
    print("Harmonic intervals (the actual language statements):")
    for i, h in enumerate(result["harmonic_intervals"]):
        print(f"  t={i}: {h['label']:8s} ({h['steps']:+d})")
    print()
    print("--- Full Justification Log ---")
    for line in result["justification_text"]:
        print(line)
    print()
    print("Frequencies (Hz):")
    print("  Cantus:      ", frequencies(result["cantus_steps"], result["origin_hz"]))
    print("  Counterpoint:", frequencies(result["counterpoint_steps"], result["origin_hz"]))


if __name__ == "__main__":
    result = generate(length=8)
    print_report(result)

    with open("generation_log.json", "w") as f:
        json.dump(result, f, indent=2)
    print("\nMachine log → generation_log.json")
