#!/usr/bin/env python3
import sys, subprocess, pathlib, markdown
H = pathlib.Path("/workspace/oroboro-research/state_summary"); sys.path.insert(0, str(H)); import addendum3d as AD
head = '''<div class="titlepage"><p class="kicker">Oroboro · 3-D mesh addendum · 28 November 2026</p><h1 class="title">The NaCl polarity mesh in 3-D: what her code defines, and what the full loop shows on a rock-salt lattice</h1>
<p class="meta">Addendum to Oroboro_State_Summary_2026-11-28.pdf (section 11 there) · task PW-28 · prepared for Caitlyn Randels</p>
<div class="status"><b>Status.</b> Speculative structural modeling only. <b>No conclusion about guilt or innocence</b>, no forensic or medical judgment, no case numbers simulated. The lattice geometry is an explicit addition of mine because her code defines none. Nothing was pushed to GitHub and nothing was sent.</div></div>'''
text = head + "\n\n" + AD.fragment("1", h="##").replace(" {.pb}", "")
(H / "Oroboro_3D_Mesh_Addendum_2026-11-28.md").write_text(text)
body = markdown.markdown(text, extensions=["tables", "md_in_html", "attr_list", "sane_lists"])
css = (H / "style.css").read_text()
html = f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Oroboro 3-D mesh addendum, 2026-11-28</title><style>{css}</style><base href="file://{H}/"></head><body>{body}</body></html>'
(H / "Oroboro_3D_Mesh_Addendum_2026-11-28.html").write_text(html)
subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", "--print-to-pdf=" + str(H / "Oroboro_3D_Mesh_Addendum_2026-11-28.pdf"), "file://" + str(H / "Oroboro_3D_Mesh_Addendum_2026-11-28.html")], check=True, capture_output=True)
print("addendum built")
