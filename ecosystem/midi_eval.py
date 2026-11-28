"""MIDI evaluation layer (REPRESENTATIONAL TRANSFORM, NOT EVIDENCE). Follows the two concrete mappings found in her repos:
 * oroboro-os/docs/Epic_Universe_Correlation_Pipeline.md (synthetic/placeholder table): velocity x 0.45 -> fountain height (m); note -> temperature (the table gives
   NO formula, so only RANK ORDER of notes is used, never a Kelvin value).
 * Paradox-Engine-via-Oroboro triggerMIDI(val): ATP += floor(val/3); radius += 4.5; membrane pulse 2.2; capture/attract if val > 75 (or dist < 450); click = 120.
Our encoding (stated rules):
   velocity = min(127, round(127 * steady-state salience / 90th-percentile salience over real observables))   [max-normalisation was tried first and is degenerate: one outlier sets the scale]
   pitch    = Ramsey: 36 + 12*(floor level + 1) + x-bin (12 bins across the house, from the steady-state position);  Peterson: 36 + min(59, round(distance from the marina / 2 km))
   onset    = dense rank of event-time start; chord = observables whose start falls in the same bin of width tau (30 min / 3 days)
Derived reads: fountain height = 0.45*vel; ATP gain = floor(vel/3); capture = vel > 75; chord span = max pitch - min pitch (spatial spread in note units)."""
import struct, numpy as np
def vlq(n):
    out = [n & 0x7F]; n >>= 7
    while n: out.append((n & 0x7F) | 0x80); n >>= 7
    return bytes(reversed(out))
def write_midi(path, notes, tpq=480):
    ev = []
    for st, du, p, v in notes: ev.append((st, 1, p, v)); ev.append((st + du, 0, p, 0))
    ev.sort(key=lambda e: (e[0], e[1])); tr = b"\x00\xff\x51\x03\x07\xa1\x20"; last = 0
    for t, on, p, v in ev: tr += vlq(t - last) + bytes([0x90 if on else 0x80, p, v]); last = t
    tr += b"\x00\xff\x2f\x00"
    open(path, "wb").write(b"MThd" + struct.pack(">IHHH", 6, 0, 1, tpq) + b"MTrk" + struct.pack(">I", len(tr)) + tr)
def encode(case, res, kind):
    """res = consensus result dict with pos_mean (tank units), s_mean; returns list of dict per real observable."""
    n0 = case.N; s = np.asarray(res["s_mean"][:n0]); p90 = np.percentile(s, 90); vel = np.clip(np.rint(127 * s / p90), 0, 127).astype(int); P = np.asarray(res["pos_mean"][:n0]); rs = case.rs
    if kind == "ramsey":
        lvl = np.clip(np.rint(P[:, 2] * rs / case.zs / 3.0), -1, 2).astype(int); x = P[:, 0] * rs; xb = np.clip(((x - x.min()) / (np.ptp(x) + 1e-9) * 12).astype(int), 0, 11)
        pitch = 36 + 12 * (lvl + 1) + xb
    else:
        dist = np.hypot(P[:, 0], P[:, 1]) * rs / 1000.0; pitch = 36 + np.minimum(59, np.rint(dist / 2).astype(int))
    t0 = case.t0; order = {v: k for k, v in enumerate(sorted(set(np.round(t0, 6))))}; onset = np.array([order[round(v, 6)] for v in t0])
    chord = np.floor(t0 / case.tau).astype(int)
    rows = [dict(id=case.ids[i], vel=int(vel[i]), pitch=int(pitch[i]), onset=int(onset[i]), chord=int(chord[i]), fountain_m=0.45 * vel[i], atp=int(vel[i] // 3), capture=bool(vel[i] > 75)) for i in range(n0)]
    # temperature rank (rank order of pitch only)
    pr = {p: k for k, p in enumerate(sorted(set(pitch)))}
    for r in rows: r["temp_rank"] = pr[r["pitch"]]
    return rows
def chords(rows):
    g = {}
    for r in rows: g.setdefault(r["chord"], []).append(r)
    out = []
    for k, v in g.items():
        if len(v) >= 3: out.append(dict(bin=k, n=len(v), ids=[x["id"] for x in v], vel_sum=sum(x["vel"] for x in v), span=max(x["pitch"] for x in v) - min(x["pitch"] for x in v), atp=sum(x["atp"] for x in v), captures=sum(x["capture"] for x in v)))
    return sorted(out, key=lambda c: -c["vel_sum"])
def save(path, rows):
    notes = [(r["onset"] * 240, 480, r["pitch"], max(1, min(127, r["vel"]))) for r in rows]; write_midi(path, notes)
