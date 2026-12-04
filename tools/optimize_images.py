#!/usr/bin/env python3
"""Generate web-optimised derivatives of the site's images.

Originals in images/ are never modified or deleted. Derivatives are written
to images/web/ and are safe to regenerate at any time:

    py tools/optimize_images.py            # build missing derivatives
    py tools/optimize_images.py --force    # rebuild everything
    py tools/optimize_images.py --report   # print a size comparison only

Requires Pillow (pip install pillow). To add a new image, put the original in
images/ and add one line to DERIVATIVES below.
"""
from __future__ import annotations

import argparse
import io
import re
import sys
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "images"
OUT = ROOT / "images" / "web"

PHOTO_Q = 78      # WebP quality for photographs
DIAGRAM_Q = 90    # WebP quality for diagrams (lossless is tried as well)

# source file -> list of (target width in px, kind)
# kind: "photo" (lossy) or "diagram" (smaller of lossless / high-quality lossy)
DERIVATIVES: dict[str, list[tuple[int, str]]] = {
    # Homepage portrait
    "profile.png": [(360, "photo"), (720, "photo")],
    # Talks & activities (archive thumbnails; the originals stay linked)
    "shipit-conference-2026.jpg": [(480, "photo")],
    "national-security-innovation-challenge-2026.jpg": [(480, "photo")],
    "expo1.jpeg": [(480, "photo")],
    "qprep.jpg": [(480, "photo")],
    "library.jpg": [(480, "photo")],
    "esa25.jpeg": [(480, "photo")],
    "ecescon16.jpeg": [(480, "photo")],
    "fosdem25.jpeg": [(480, "photo")],
    "ntuahack24.jpeg": [(480, "photo")],
    "fosscomm24.jpeg": [(480, "photo")],
    "airv24.jpeg": [(480, "photo")],
    # Journal: Harnessing Chaos
    "cloudflare.jpg": [(900, "photo")],
    "plasma.jpg": [(240, "photo"), (1400, "photo")],
    "c270.png": [(1200, "photo")],
    "Plasma_Architecture.png": [(1600, "diagram")],
    # Research figures and archive thumbnails
    "pqtls-lab-architecture.png": [(240, "diagram"), (900, "diagram")],
    "SemCom.png": [(240, "diagram"), (1200, "diagram")],
    "physical_layer.png": [(240, "diagram")],
    "Entropy_Board.png": [(240, "diagram")],
    "Lateral_Movement.png": [(240, "diagram")],
    "steganography.png": [(240, "diagram")],
    "adverarial.png": [(240, "diagram")],
    "quantum.png": [(240, "photo")],
    "scada.png": [(240, "diagram")],
    # Journal: Between Rock and Reason (personal photographs and guidebook scans)
    "varasova/varasova-from-the-sea.jpg": [(760, "photo")],
    "varasova/belay-above-the-sea.jpg": [(760, "photo")],
    "varasova/climbing-above-the-sea.jpg": [(760, "photo")],
    "varasova/on-the-wall.jpg": [(760, "photo")],
    "varasova/belay-ledge.jpg": [(760, "photo")],
    "varasova/evening-below-the-cliffs.jpg": [(1200, "photo")],
    "varasova/hist-classic-ridge-sunset.jpg": [(600, "photo")],
    "varasova/hist-1959-first-published-ascent.jpg": [(600, "photo")],
    "varasova/hist-1962-rescue-helicopter.jpg": [(600, "photo")],
    "varasova/hist-1959-leontiadis.jpg": [(600, "photo")],
    "varasova/hist-korres-diegersi.jpg": [(600, "photo")],
    "varasova/hist-1976-chaitoglou.jpg": [(600, "photo")],
    "varasova/hist-agnoglou-remali.jpg": [(600, "photo")],
    "varasova/hist-spasmena-topo.jpg": [(1000, "photo")],
    "varasova/hist-pinocchio-entry.jpg": [(600, "diagram")],
    # Journal: A Prime Suspect
    "gimps/prime95-laptop.jpg": [(760, "photo")],
    "gimps/prime95-assignment.png": [(1400, "diagram")],
    "gimps/gimps-exponent-report.png": [(1400, "diagram")],
    # Journal: A Mountain Odyssey (personal photographs)
    "panachaiko/patras-at-dusk.jpg": [(1200, "photo")],
    "panachaiko/tent-and-shelter.jpg": [(1200, "photo")],
    # star-trails-over-the-shelter.jpg is served as the original JPEG: WebP loses the faint trails
    "panachaiko/moonlit-ascent.jpg": [(760, "photo")],
    "panachaiko/first-light.jpg": [(760, "photo")],
    "panachaiko/sunrise-at-palavos.jpg": [(1200, "photo")],
    "panachaiko/summit-marker.jpg": [(760, "photo")],
    "panachaiko/return-to-the-shelter.jpg": [(760, "photo")],
    # Library page
    "tree.png": [(360, "diagram")],
}


def slug(name: str) -> str:
    stem = Path(name).stem.lower()
    return re.sub(r"[^a-z0-9]+", "-", stem).strip("-")


def flatten(im: Image.Image, keep_alpha: bool) -> Image.Image:
    im = ImageOps.exif_transpose(im)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        if keep_alpha and im.getextrema()[3][0] < 255:
            return im
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
        bg.alpha_composite(im)
        return bg.convert("RGB")
    return im.convert("RGB")


def encode(im: Image.Image, kind: str) -> bytes:
    candidates = []
    q = PHOTO_Q if kind == "photo" else DIAGRAM_Q
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=q, method=6)
    candidates.append(buf.getvalue())
    if kind == "diagram":
        buf = io.BytesIO()
        im.save(buf, "WEBP", lossless=True, quality=100, method=6)
        candidates.append(buf.getvalue())
    return min(candidates, key=len)


def build(force: bool) -> list[tuple[str, int, int]]:
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for name, targets in DERIVATIVES.items():
        src = SRC / name
        if not src.exists():
            print(f"missing source: images/{name}", file=sys.stderr)
            continue
        with Image.open(src) as original:
            base = flatten(original, keep_alpha=True)
            for width, kind in targets:
                dest = OUT / f"{slug(name)}-{width}.webp"
                if dest.exists() and not force:
                    rows.append((dest.name, src.stat().st_size, dest.stat().st_size))
                    continue
                im = base
                if im.width > width:
                    h = round(im.height * width / im.width)
                    im = im.resize((width, h), Image.LANCZOS)
                dest.write_bytes(encode(im, kind))
                rows.append((dest.name, src.stat().st_size, dest.stat().st_size))
    build_icons(force)
    build_social(force)
    return rows


def build_icons(force: bool) -> None:
    """Square favicons from the pixel-art portrait (top square of the image)."""
    src = SRC / "pixel image.png"
    if not src.exists():
        return
    with Image.open(src) as im:
        im = im.convert("RGBA")
        side = min(im.size)
        square = im.crop((0, 0, side, side))
        for size, name in ((32, "favicon-32.png"), (180, "apple-touch-icon.png")):
            dest = OUT / name
            if dest.exists() and not force:
                continue
            square.resize((size, size), Image.LANCZOS).save(dest, optimize=True)


def build_social(force: bool) -> None:
    """1200x630 Open Graph image: the portrait on the site's navy."""
    dest = OUT / "og-default.jpg"
    src = SRC / "profile.png"
    if (dest.exists() and not force) or not src.exists():
        return
    canvas = Image.new("RGB", (1200, 630), (15, 23, 42))
    with Image.open(src) as im:
        im = flatten(im, keep_alpha=False)
        h = 630
        w = round(im.width * h / im.height)
        im = im.resize((w, h), Image.LANCZOS)
        canvas.paste(im, ((1200 - w) // 2, 0))
    canvas.save(dest, "JPEG", quality=84, optimize=True, progressive=True)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--force", action="store_true", help="rebuild all derivatives")
    ap.add_argument("--report", action="store_true", help="only print sizes")
    args = ap.parse_args()
    rows = build(force=args.force and not args.report)
    total_src = sum({r[0]: r[1] for r in rows}.values())
    print(f"{'derivative':48s} {'original':>10s} {'webp':>9s}")
    for name, a, b in rows:
        print(f"{name:48s} {a/1024:9.0f}K {b/1024:8.0f}K")
    print(f"{len(rows)} derivatives in images/web/ (originals untouched)")


if __name__ == "__main__":
    main()
