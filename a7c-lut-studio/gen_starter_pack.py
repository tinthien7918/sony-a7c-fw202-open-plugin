#!/usr/bin/env python3
"""Generate starter_8films.bin using the exact same 8 procedural film looks and verify via official a7c_pack_lut_bundle.py."""
from __future__ import annotations

import math
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parent / "sony-a7c-open-plugin-main" / "tools"))
import a7c_pack_lut_bundle as packer


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def scurve(x: float, contrast: float = 0.0, lift: float = 0.0, rolloff: float = 0.0) -> float:
    y = x + contrast * math.sin(math.pi * 2.0 * x) * -0.14 if contrast else x
    return clamp(lift + y * (1.0 - lift - rolloff))


def fit_fn(fn, name: str, look_id: str) -> dict:
    # Build 17^3 .cube text in memory and pass through official convert pipeline
    size = 17
    lines = [f'TITLE "{name}"', f"LUT_3D_SIZE {size}"]
    for bi in range(size):
        b = bi / (size - 1)
        for gi in range(size):
            g = gi / (size - 1)
            for ri in range(size):
                r = ri / (size - 1)
                ro, go, bo = fn(r, g, b)
                lines.append(f"{ro:.6f} {go:.6f} {bo:.6f}")
    tmp_cube = BASE / f"_tmp_{look_id}.cube"
    tmp_cube.write_text("\n".join(lines) + "\n", encoding="utf-8")
    try:
        return packer.convert_cube_to_recipe(tmp_cube, look_id=look_id, name=name)
    finally:
        tmp_cube.unlink(missing_ok=True)


LOOK_DEFS = [
    ("portra-400", "Kodak Portra 400", lambda r, g, b: (
        clamp(scurve(r, 0.18, 0.025, 0.01)*1.03 + scurve(g, 0.16, 0.022, 0.015)*0.02 - scurve(b, 0.12, 0.032, 0.045)*0.03),
        clamp(scurve(r, 0.18, 0.025, 0.01)*0.01 + scurve(g, 0.16, 0.022, 0.015)*0.99 + scurve(b, 0.12, 0.032, 0.045)*0.01),
        clamp(scurve(r, 0.18, 0.025, 0.01)*-0.02 + scurve(g, 0.16, 0.022, 0.015)*0.05 + scurve(b, 0.12, 0.032, 0.045)*0.94),
    )),
    ("kodak-gold-200", "Kodak Gold 200", lambda r, g, b: (
        clamp(scurve(r, 0.28, 0.02, 0.0)*1.08 + scurve(g, 0.25, 0.015, 0.01)*0.03 - scurve(b, 0.22, 0.01, 0.07)*0.06),
        clamp(scurve(r, 0.28, 0.02, 0.0)*0.04 + scurve(g, 0.25, 0.015, 0.01)*0.98 - scurve(b, 0.22, 0.01, 0.07)*0.02),
        clamp(scurve(r, 0.28, 0.02, 0.0)*-0.04 + scurve(g, 0.25, 0.015, 0.01)*0.04 + scurve(b, 0.22, 0.01, 0.07)*0.91),
    )),
    ("cinestill-800t", "CineStill 800T", lambda r, g, b: (
        clamp(scurve(r, 0.35, 0.015, 0.0)*1.04 - scurve(g, 0.32, 0.025, 0.01)*0.02 - scurve(b, 0.28, 0.055, 0.02)*0.02),
        clamp(-scurve(r, 0.35, 0.015, 0.0)*0.01 + scurve(g, 0.32, 0.025, 0.01)*1.01 + scurve(b, 0.28, 0.055, 0.02)*0.02),
        clamp(-scurve(r, 0.35, 0.015, 0.0)*0.03 + scurve(g, 0.32, 0.025, 0.01)*0.06 + scurve(b, 0.28, 0.055, 0.02)*1.04),
    )),
    ("kodak-2383", "Kodak 2383 Cinema", lambda r, g, b: (
        clamp(scurve(r, 0.55, 0.01, 0.01)*1.07 - scurve(g, 0.52, 0.015, 0.015)*0.03 - scurve(b, 0.48, 0.025, 0.04)*0.04),
        clamp(scurve(r, 0.55, 0.01, 0.01)*0.01 + scurve(g, 0.52, 0.015, 0.015)*0.98 + scurve(b, 0.48, 0.025, 0.04)*0.02),
        clamp(-scurve(r, 0.55, 0.01, 0.01)*0.05 + scurve(g, 0.52, 0.015, 0.015)*0.08 + scurve(b, 0.48, 0.025, 0.04)*0.96),
    )),
    ("fuji-eterna", "Fuji Eterna Cinema", lambda r, g, b: (
        lambda lr, lg, lb: (
            lambda l: (clamp(l + (lr - l)*0.80), clamp(l + (lg - l)*0.816), clamp(l + (lb - l)*0.784))
        )(0.299*lr + 0.587*lg + 0.114*lb)
    )(scurve(r, -0.15, 0.045, 0.03), scurve(g, -0.15, 0.048, 0.025), scurve(b, -0.15, 0.052, 0.035))),
    ("fuji-reala-ace", "Fuji Reala Ace", lambda r, g, b: (
        clamp(scurve(r, 0.36, 0.008, 0.01)*1.03 - scurve(g, 0.36, 0.010, 0.01)*0.01 - scurve(b, 0.34, 0.012, 0.018)*0.02),
        clamp(scurve(r, 0.36, 0.008, 0.01)*0.01 + scurve(g, 0.36, 0.010, 0.01)*1.01 - scurve(b, 0.34, 0.012, 0.018)*0.01),
        clamp(-scurve(r, 0.36, 0.008, 0.01)*0.02 + scurve(g, 0.36, 0.010, 0.01)*0.03 + scurve(b, 0.34, 0.012, 0.018)*0.99),
    )),
    ("leica-mono", "Leica High-Contrast BW", lambda r, g, b: (
        lambda c: (c, c, c)
    )(scurve(clamp(0.34*r + 0.54*g + 0.12*b), 0.65, 0.005, 0.0))),
    ("arri-natural", "ARRI Natural Rec709", lambda r, g, b: (
        lambda rr, rg, rb: (
            clamp(scurve(rr, 0.22, 0.012, 0.015)*1.02 + scurve(rg, 0.22, 0.012, 0.015)*0.01 - scurve(rb, 0.20, 0.015, 0.022)*0.02),
            clamp(scurve(rg, 0.22, 0.012, 0.015)*1.0 + scurve(rb, 0.20, 0.015, 0.022)*0.01),
            clamp(-scurve(rr, 0.22, 0.012, 0.015)*0.01 + scurve(rg, 0.22, 0.012, 0.015)*0.02 + scurve(rb, 0.20, 0.015, 0.022)*0.98),
        )
    )(clamp((r*1.12)/(1.0+0.14*r)), clamp((g*1.12)/(1.0+0.14*g)), clamp((b*1.12)/(1.0+0.14*b)))),
]

recipes = [fit_fn(fn, name, lid) for lid, name, fn in LOOK_DEFS]
blob = packer.pack_bundle(recipes)
out_bin = BASE / "starter_8films.bin"
out_bin.write_bytes(blob)
info = packer.inspect_bundle(blob)
print(f"[PASS] Generated & verified {out_bin} ({len(blob)} B), CRC32=0x{info['file_crc32']:08x}, count={info['count']}")
for idx, r in enumerate(info["looks"], 1):
    print(f"  {idx:02d}  id={r['id']:16s} grid={int(r['grid_enabled'])} name={r['name']}")
