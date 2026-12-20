"""
Simple deterministic renderer.
Turns interval-language output into a wav using pure sine or loaded samples.
No neural anything. Exact frequencies from the 19edo table.
"""

import numpy as np
from scipy.io.wavfile import write
from typing import List
from interval_language import EDO


def synth_line(steps: List[int], origin_hz: float, sr: int = 44100, note_dur: float = 0.7) -> np.ndarray:
    """Render one voice as consecutive pure tones."""
    audio = []
    for s in steps:
        freq = origin_hz * (2 ** (s / EDO))
        t = np.linspace(0, note_dur, int(sr * note_dur), endpoint=False)
        # simple envelope
        env = np.ones_like(t)
        attack = int(0.03 * sr)
        release = int(0.08 * sr)
        env[:attack] = np.linspace(0, 1, attack)
        env[-release:] = np.linspace(1, 0, release)
        wave = 0.3 * env * np.sin(2 * np.pi * freq * t)
        audio.append(wave)
    return np.concatenate(audio)


def render_duo(cantus_steps: List[int], counter_steps: List[int],
               origin_hz: float = 220.0, filename: str = "output.wav"):
    sr = 44100
    c = synth_line(cantus_steps, origin_hz, sr)
    p = synth_line(counter_steps, origin_hz, sr)

    # match lengths
    n = min(len(c), len(p))
    mix = c[:n] + p[:n]
    mix = mix / np.max(np.abs(mix)) * 0.9
    mix_i16 = (mix * 32767).astype(np.int16)

    write(filename, sr, mix_i16)
    print(f"Wrote {filename}")


if __name__ == "__main__":
    from generator import generate
    result = generate(length=8)
    render_duo(
        result["cantus_steps"],
        result["counterpoint_steps"],
        result["origin_hz"],
        "19edo_fux_s1.wav"
    )
