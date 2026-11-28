#!/usr/bin/env python3
"""Wrap a PNG in an SVG with the pixels embedded as base64 (text-only transport; the pixels are NOT vector-traced).
Large images are downscaled to max 1500 px wide; if the PNG form is still over ~300 KB it is embedded as JPEG (quality 85) instead, to keep the repository small.
Usage: png_to_svg.py in.png out.svg"""
import sys, io, base64
from PIL import Image
src, dst = sys.argv[1:3]
im = Image.open(src).convert("RGBA" if "A" in Image.open(src).mode else "RGB")
if im.width > 1500: im = im.resize((1500, round(im.height * 1500 / im.width)), Image.LANCZOS)
q = im.convert("RGB").quantize(256, method=Image.MEDIANCUT) if im.mode == "RGB" else im
buf = io.BytesIO(); q.save(buf, "PNG", optimize=True); b = base64.b64encode(buf.getvalue()).decode()
mime = "png"
if len(b) > 400000:
    buf = io.BytesIO(); im.convert("RGB").save(buf, "JPEG", quality=85, optimize=True); b = base64.b64encode(buf.getvalue()).decode(); mime = "jpeg"
w, h = im.size
open(dst, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><image width="{w}" height="{h}" xlink:href="data:image/{mime};base64,{b}"/></svg>\n')
print(dst, len(b))
