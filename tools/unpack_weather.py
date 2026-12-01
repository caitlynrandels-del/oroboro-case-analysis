#!/usr/bin/env python3
"""Rebuild the original weather-eco tree from the text-only GitHub copies.

From the repository root:

    python3 tools/unpack_weather.py
    python3 tools/unpack_weather.py --dest /workspace/weather-eco

What it does:
  - concatenates weather/_packed/*.part-NNNN.b64, base64-decodes them, and
    checks the archive sha256 in weather/MANIFEST.json
  - extracts the tar.gz / tar.xz archives so data/raw, data/v2/raw, out/runs,
    original PNGs, and other binary files sit at their original paths
  - decodes weather/code/_lz76.so.b64 and weather/midi/*.mid.b64
  - leaves already-present text files (code, json, csv, logs) untouched

SVG wrappers in weather/figs/ are a viewing form (pixels embedded; large
ones may be JPEG-compressed per tools/png_to_svg.py). The original PNG/GIF
bytes are restored from the other-binary archive.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import sys
import tarfile
from pathlib import Path


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def decode_b64_file(src: Path, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    data = base64.b64decode(src.read_text())
    dest.write_bytes(data)


def assemble_archive(weather: Path, packed_info: dict) -> Path:
    packed_dir = weather / "_packed"
    chunks = []
    for part in packed_info["parts"]:
        rel = part["file"]
        name = Path(rel).name
        p = packed_dir / name
        if not p.exists():
            raise SystemExit(f"missing packed part: {p}")
        chunk = base64.b64decode(p.read_text())
        got = sha256_bytes(chunk)
        if got != part["sha256"]:
            raise SystemExit(f"sha256 mismatch for {p}: {got} != {part['sha256']}")
        if len(chunk) != part["bytes"]:
            raise SystemExit(f"size mismatch for {p}")
        chunks.append(chunk)
    data = b"".join(chunks)
    got = sha256_bytes(data)
    if got != packed_info["sha256"]:
        raise SystemExit(
            f"archive sha256 mismatch for {packed_info['archive']}: {got} != {packed_info['sha256']}"
        )
    out = packed_dir / packed_info["archive"]
    out.write_bytes(data)
    print(f"  assembled {out.name} ({len(data)} bytes, sha256 ok)")
    return out


def extract_tar(archive: Path, dest: Path) -> None:
    with tarfile.open(archive, "r:*") as tf:
        try:
            tf.extractall(dest, filter="data")
        except TypeError:
            tf.extractall(dest)
    print(f"  extracted {archive.name} -> {dest}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--repo",
        type=Path,
        default=None,
        help="repository root (default: parent of tools/)",
    )
    ap.add_argument(
        "--dest",
        type=Path,
        default=None,
        help="where to extract (default: <repo>/weather)",
    )
    ap.add_argument(
        "--keep-archives",
        action="store_true",
        help="leave the reassembled tar.gz/tar.xz files in weather/_packed/",
    )
    args = ap.parse_args()
    repo = args.repo or Path(__file__).resolve().parent.parent
    weather = repo / "weather"
    dest = args.dest or weather
    man_path = weather / "MANIFEST.json"
    if not man_path.exists():
        raise SystemExit(f"no manifest at {man_path}")
    man = json.loads(man_path.read_text())
    dest.mkdir(parents=True, exist_ok=True)

    print("assembling packed archives...")
    for info in man["packed"]:
        archive = assemble_archive(weather, info)
        extract_tar(archive, dest)
        if not args.keep_archives:
            archive.unlink()

    so_b64 = weather / "code" / "_lz76.so.b64"
    if so_b64.exists():
        decode_b64_file(so_b64, dest / "code" / "_lz76.so")
        print("  decoded code/_lz76.so")

    midi_dir = dest / "midi"
    midi_dir.mkdir(parents=True, exist_ok=True)
    src_midi = weather / "midi"
    for p in sorted(src_midi.glob("*.mid.b64")):
        decode_b64_file(p, midi_dir / p.name[:-4])
        print(f"  decoded midi/{p.name[:-4]}")

    by_src = {r["src"]: r for r in man["files"]}
    mismatches = 0
    checked = 0
    missing = 0
    for rel, rec in by_src.items():
        p = dest / rel
        if rec["how"] == "svg-wrapper+archive":
            if p.exists() and sha256_file(p) == rec["sha256"]:
                checked += 1
            elif not p.exists():
                missing += 1
                print(f"  missing after unpack: {rel}")
            continue
        if rec["how"] in {"direct"}:
            # already present when dest is the weather/ folder
            if p.exists() and sha256_file(p) == rec["sha256"]:
                checked += 1
            elif not p.exists():
                missing += 1
                print(f"  missing after unpack: {rel}")
            continue
        if rec["how"] in {"mid.b64", "so.b64", "archive"}:
            if not p.exists():
                missing += 1
                print(f"  missing after unpack: {rel}")
                continue
            got = sha256_file(p)
            if got != rec["sha256"]:
                print(f"  WARN sha256 mismatch after unpack: {rel}")
                mismatches += 1
            else:
                checked += 1
    print(f"verified {checked} restored files against MANIFEST.json "
          f"({mismatches} mismatches, {missing} missing)")
    print("done.")
    return 1 if mismatches or missing else 0


if __name__ == "__main__":
    sys.exit(main())
