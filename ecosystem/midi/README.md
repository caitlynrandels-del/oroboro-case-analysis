# MIDI read-outs (text forms)

The connector used to publish this repo is text-only, so the `.mid` files are stored as base64 and as per-observable tables.

- `*_midi_table.csv`: one row per observable (id, velocity, pitch, onset rank, chord/time bin, fountain height m, ATP, capture flag, temperature rank) at the primary seed.
- `*_ecosystem.mid.b64`: the Standard MIDI File. Decode with `base64 -d ramsey_ecosystem.mid.b64 > ramsey_ecosystem.mid`.
- Regenerate from a run with `python3 analyze.py` (see `../midi_eval.py`).

The mapping (velocity = min(127, round(127 x salience / 90th-percentile salience)), position-based pitch, event-time onset, capture = velocity > 75, fountain = velocity x 0.45) is a representational transform, not evidence.
