# MIDI read-outs (text forms)

The connector used to publish this repo is text-only, so the `.mid` files are stored as base64.

- `*_whole_consensus.mid.b64`: the Standard MIDI File. Decode with `base64 -d C1_whole_consensus.mid.b64 > C1_whole_consensus.mid` or run `python3 tools/unpack_weather.py` from the repo root.
- These are representational transforms of tank state, not forecasts.
