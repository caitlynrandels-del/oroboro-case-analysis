#!/usr/bin/env python3
"""Structural map of the Oroboro hub as run on the Peterson claim nodes (data flow + the recursive loop). Numbers are read from peterson_pass_result.json."""
import json, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
D = "/workspace/oroboro-research/state_summary/peterson_pass/"
r = json.load(open(D + "peterson_pass_result.json"))["A_primary"]
g = {k: sum(1 for n in r["nodes"] if n["gate"] == k) for k in ("commit", "buffer", "recycle")}
fig, ax = plt.subplots(figsize=(11, 7.6), dpi=200); ax.set_xlim(0, 22); ax.set_ylim(0, 15); ax.axis("off")
GREEN, AMBER, GREY, BLUE = "#d8f0df", "#fdebc8", "#e3e3e8", "#dbe6f7"
B = {}
def box(key, x, y, w, h, title, body, col):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05,rounding_size=0.25", fc=col, ec="#333", lw=1.0))
    ax.text(x + w / 2, y + h - 0.35, title, ha="center", va="top", fontsize=8.6, weight="bold")
    ax.text(x + w / 2, y + h - 1.0, body, ha="center", va="top", fontsize=6.6, linespacing=1.25)
    B[key] = (x, y, w, h)
def arrow(a, b, rad=0.0, sa="r", sb="l", color="#222", ls="-", lw=1.4, label=None):
    def pos(k, s):
        x, y, w, h = B[k]; return {"r": (x + w, y + h / 2), "l": (x, y + h / 2), "t": (x + w / 2, y + h), "b": (x + w / 2, y)}[s]
    p, q = pos(a, sa), pos(b, sb)
    ax.add_patch(FancyArrowPatch(p, q, connectionstyle=f"arc3,rad={rad}", arrowstyle="-|>", mutation_scale=12, lw=lw, color=color, ls=ls))
    if label: ax.text((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + 0.25, label, fontsize=6, ha="center", color=color)
W, H = 4.6, 2.9
# row 1
box("in", 0.3, 11.6, W, H, "INPUT: claim nodes", f"{r['n_nodes']} nodes, {r['n_edges']} typed edges\n(support / contradict / co-cited / provenance)\npass 2 adds 16 overlay anchors +\nneutral co-location edges\neach node: short quote + public URL", BLUE)
box("gen", 5.9, 11.6, W, H, "GENESIS", f"origin identity ledger; mirrors every node\n('I am the OG avatar', weight inf)\nseeds {r['mesh']['components_seeded_by_genesis']} polarity components\n(anchors for the mesh)", GREEN)
box("nex", 11.5, 11.6, W, H, "NEXUS", f"registers {r['nexus']['registered']} entries ({r['n_nodes']} nodes + state)\narchives {r['nexus']['archived_telemetry']} telemetry rows\nrecombines parts into the whole", GREEN)
box("oas", 17.1, 11.6, 4.6, H, "OASIS (threshold 0.65)", f"salience = w.[novelty, tension,\ncoherence, resonance]\nfinal gates: commit {g['commit']} / buffer {g['buffer']} / recycle {g['recycle']}\n(feature glue is labelled; see report)", GREEN)
# row 2
box("pg", 17.1, 7.7, 4.6, H, "PRINCIPLESGATE / ADAPTORDIE", f"apply_score + veto ran every iteration:\n{r['principles_gate']['score_modifications_total']} score changes, {r['principles_gate']['vetoes_total']} vetoes (never fired)\nAdaptOrDie: not applicable to claims", AMBER)
box("nacl", 11.5, 7.7, W, H, "NaCl POLARITY MESH", f"{r['mesh']['mesh_nodes']} mesh nodes / {r['mesh']['mesh_edges']} edges\nsupport: same charge; contradict: opposite\nfrustrated odd loops left open: {len(r['mesh']['frustrated'])}", GREEN)
box("dic", 5.9, 7.7, W, H, "DICTATOR", f"stream-to-text: one entry per kind\nper iteration -> Transcriber\n({r['transcriber']['chronicles']} entries over {r['iterations']} iterations)", GREEN)
box("tra", 0.3, 7.7, W, H, "TRANSCRIBER", f"lexicon / chronicles / anonymous log\nchronicles {r['transcriber']['chronicles']}; anonymous (critical) log {r['transcriber']['anonymous_log']}\n(critical kinds not used: all kinds 'clear' in Run A)", GREEN)
# row 3
box("lev", 0.3, 3.8, W, H, "LEVY", f"weight / toll ledger; EMA feeds damper\ntotal weight {r['levy']['total_weight']:.0f}; Levy salience propagates\nover agree edges (flat kind weights in Run A)", GREEN)
box("sp", 5.9, 3.8, W, H, "SPONGE", f"holds buffered (not yet admitted) claims\nheld {r['sponge']['final_held']} of capacity 50 (fill {r['sponge']['final_fill']:.2f});\nhard cap 100 never reached", GREEN)
box("del", 11.5, 3.8, W, H, "DELTA RECONCILIATION", f"reduced per-cluster copy vs whole (relay)\n{len(r['delta_reconciliation']['contradictions'])} contradictions flagged,\n0 marked resolved; period-{r['period']} isolate cycle", AMBER)
box("dam", 17.1, 3.8, 4.6, H, "DAMPER / HOMEOSTASIS", f"pressure raises admission threshold;\nrest load 40; H final {r['principles_gate']['final_H']:.2f};\npressure stayed ~0 (no spike)", GREEN)
# loop band
loop = ["ISOLATE", "REDUCE", "PROCESS", "RECONCILE (delta)", "RECOMBINE"]
for i, t in enumerate(loop):
    x = 1.1 + i * 4.15
    ax.add_patch(FancyBboxPatch((x, 0.35), 3.5, 1.5, boxstyle="round,pad=0.04,rounding_size=0.2", fc="#ece4f7", ec="#5a3e9b", lw=1.0)); ax.text(x + 1.75, 1.1, t, ha="center", va="center", fontsize=8, weight="bold")
    if i: ax.add_patch(FancyArrowPatch((x - 0.65, 1.1), (x, 1.1), arrowstyle="-|>", mutation_scale=11, lw=1.3, color="#5a3e9b"))
ax.text(11, 2.3, f"RECURSIVE LOOP (relay OroboroPipeline): pass 1 ran {r['iterations']} iterations, state then repeats with period {r['period']} (not a fixed point)", ha="center", fontsize=7.4, color="#5a3e9b", weight="bold")
ax.add_patch(FancyArrowPatch((20.9, 1.85), (20.9, 2.45), arrowstyle="-|>", mutation_scale=10, lw=1.2, color="#5a3e9b"))
# flows
arrow("in", "gen"); arrow("gen", "nex"); arrow("nex", "oas"); arrow("oas", "pg", sa="b", sb="t"); arrow("pg", "nacl", sa="l", sb="r"); arrow("nacl", "dic", sa="l", sb="r"); arrow("dic", "tra", sa="l", sb="r")
arrow("tra", "lev", sa="b", sb="t"); arrow("lev", "sp", sa="r", sb="l"); arrow("sp", "del", sa="r", sb="l"); arrow("del", "dam", sa="r", sb="l")
arrow("dam", "oas", sa="r", sb="r", rad=-0.55, color="#b45309", ls="--", label=None)
ax.text(21.95, 9.9, "threshold\nfeedback", fontsize=6, color="#b45309", ha="center", rotation=90, va="center")
arrow("nacl", "nex", sa="t", sb="b", color="#0b5d8a", ls=":"); ax.text(14.0, 11.1, "consensus lock state -> Nexus registry", fontsize=5.8, color="#0b5d8a")
ax.add_patch(FancyArrowPatch((11.5 + W / 2, 3.8), (11.5 + W / 2, 1.9), arrowstyle="-|>", mutation_scale=10, lw=1.1, color="#5a3e9b"))
ax.add_patch(FancyArrowPatch((1.1 + 4 * 4.15 + 1.75, 1.85), (13.8, 11.6), connectionstyle="arc3,rad=0.0", arrowstyle="-|>", mutation_scale=10, lw=0.9, ls="--", color="#5a3e9b", alpha=0.0))
ax.text(11, 14.45, "pass 2 re-enters at INPUT: map/timeline overlay anchors and neutral co-location edges (see overlay figures)", ha="center", fontsize=7, color="#5a3e9b", style="italic")
ax.text(11, 14.85, "Oroboro hub as run on the Peterson claim nodes: data flow and loop (speculative structural map; no verdict)", ha="center", fontsize=10, weight="bold")
for x, c, t in [(0.4, GREEN, "ran, logged output"), (3.6, AMBER, "ran; never fired / flags only"), (7.6, GREY, "not applicable"), (10.0, "#ece4f7", "loop stage")]:
    ax.add_patch(FancyBboxPatch((x, 2.55), 0.45, 0.3, boxstyle="round,pad=0.02", fc=c, ec="#333", lw=0.6)); ax.text(x + 0.6, 2.7, t, fontsize=6.4, va="center")
ax.text(21.2, 2.55, "recombined whole is re-registered in NEXUS\n(next iteration)", fontsize=6, color="#5a3e9b", ha="right", va="center")
fig.text(0.01, 0.003, "Component code: Caitlyn Randels' oro_native.py / oro_mesh.py / oroboro-relay oroboro-core.js (unchanged); Sponge: metastatic_cascade_model.SpongeCompartment. Counts are from Run A (primary) in peterson_pass_result.json.", fontsize=5.8)
fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.02); fig.savefig(D + "maps/fig_hub_structure.png")
print("ok")
