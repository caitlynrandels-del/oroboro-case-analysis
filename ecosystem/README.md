# Oroboro ecosystem tank (Ramsey + Peterson), 2026-11-28

NOTE: `oroboro_ecosystem.py` does not exist in any of the cloned repos or on this box; the tank here is new code
that imports the repo components (Genesis, Nexus, Transcriber, Dictator, LevyLedger, PrinciplesGate, PolarityMesh,
BookkeepingSponge, relay driver) unchanged.

Run:  python3 runner.py --case ramsey --seed 20261128
      python3 runner.py --case peterson --config config_default.json --set '{"proximity_threshold":0.4}'
      python3 runner.py --ensemble --workers 7          # 230 runs: 16 default seeds + 19 variants x 4 (both: 8 / x2)
      python3 analyze.py   (REUSE_BINARY=1 skips the slow note statistics)   python3 figs.py
All parameters live in config_default.json (seed, proximity_threshold, oasis_threshold, buffer_fraction, oasis_weights,
levy_weights, movement_scale, overlap_distance, overlap_tau, rs_scale, tau_scale, spring_cap, pop-up rates ...).
Outputs: out/runs/*.pkl, out/summary.json, out/popup_logs.json (every pop-up of every run), out/midi/*.mid, figs/*.png.
Speculative structural modelling on public records only; encodings (binary, MIDI) are representational transforms, not evidence.

## In this repo
Run `bash ../setup_workspace.sh` first (symlinks this folder to /workspace/ecosystem and clones the public Oroboro repos). Figures are SVG-wrapped in `figs/`; MIDI is in `midi/` as CSV and base64. `out/runs/` is git-ignored: regenerate with the ensemble command above (about 27 MB).
