# Interval-Language Generator

Deterministic (“hard”) AI music system.

- Reasoning happens in **intervals and relations**, not MIDI numbers.
- 19edo native.
- Fux Species 1 counterpoint as the grammatical core.
- Barbell scoring (safe pole + extreme pole) to make regression to the mean structurally difficult.
- Every note carries a full, inspectable justification.

## Core Idea

Notes are a language.  
The system thinks in interval statements (“this creates a 19edo major third that resolves by contrary motion”) rather than in abstract pitch-class tokens.  
Absolute step numbers exist only as coordinates at render time.

## Files

- `interval_language.py` — pure interval / relation substrate
- `fux_engine.py` — Species 1 engine + barbell ranking + decision logging
- `generator.py` — top-level loop + report
- `render.py` — exact-frequency sine renderer (no neural codec)
- `generation_log.json` — complete machine-readable decision trace
- `19edo_fux_s1.wav` — example output

## Run

```bash
pip install -r requirements.txt
python generator.py          # prints full justification log
python render.py             # writes wav
```

## Design Constraints Satisfied

1. **Deterministic** — same inputs → same outputs. No sampling, no temperature.
2. **Interval-native** — candidates and scoring operate on Interval objects and harmonic/melodic relations.
3. **Justifiable** — every choice records legal candidates, safe score, extreme score, and natural-language reason. An external critic can be answered note-by-note from the log.
4. **Anti-mean** — barbell weights heavily reward 19edo characteristic thirds/sixths and expressive leaps while the middle of the preference space is starved.
5. **Soul / choice** — the extreme pole encodes aesthetic preference; changing its weights changes character without breaking legality or determinism.
6. **Portable loop** — any agent can call `generate()` and receive both audio coordinates and the complete argument for every note.

## Next Natural Extensions

- Species 2–5
- Explicit contrary / oblique / similar motion scoring
- Multi-voice
- Real sample bank instead of sines (still driven by the same interval decisions)
- Meta-agent that can edit the barbell weights while the core remains deterministic

This is the skeleton of a system that can write a piece and then successfully argue for every single note.
