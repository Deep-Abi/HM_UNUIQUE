#!/usr/bin/env python3
"""Re-encode the large page images (Batch 37) at ~2x their rendered CSS size.

Why: the AVIF/WebP/JPG masters of these images were 1254-1672px wide but are shown at 200-575 CSS px,
so every visit downloaded 220-240 KB per image. This keeps the same file names, the same aspect
ratio and the same three formats (AVIF, WebP, JPG fallback), so no HTML has to change.

Usage:  python3 scripts/optimize_images.py plan.json [--apply]
plan.json entries: {"base": "assets/images/...", "stem": "...", "nat": [w, h], "maxw": <rendered css px>}
The JPG is the source for all three outputs. Without --apply nothing is written.
RUN ONCE: --apply overwrites the JPG too, so a second run would re-compress already-optimised files.
The pre-optimisation originals are in the Batch 37 backup folder (backup_pre_seo_batch37).
"""
import io, json, math, os, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = {"avif": dict(quality=70, speed=3), "webp": dict(quality=85, method=6), "jpg": dict(quality=85, optimize=True, progressive=True)}


def target_size(nat, maxw):
    w, h = nat
    want_w = min(w, int(math.ceil(maxw * 2 / 8.0) * 8))  # 2x the largest rendered width
    if want_w >= w:
        return w, h
    return want_w, max(1, round(h * want_w / w))


def encode(im, fmt):
    buf = io.BytesIO()
    im.save(buf, {"jpg": "JPEG"}.get(fmt, fmt.upper()), **Q[fmt])
    return buf.getvalue()


def main():
    plan = json.load(open(sys.argv[1]))
    apply = "--apply" in sys.argv
    for e in plan:
        src = os.path.join(ROOT, e["base"], "jpg", e["stem"] + ".jpg")
        im = Image.open(src).convert("RGB")
        size = target_size(im.size, e["maxw"])
        out = im if size == im.size else im.resize(size, Image.LANCZOS)
        for fmt in ("avif", "webp", "jpg"):
            path = os.path.join(ROOT, e["base"], fmt, e["stem"] + "." + fmt)
            data = encode(out, fmt)
            old = os.path.getsize(path)
            keep = len(data) < old
            print(f"{e['base']}/{fmt}/{e['stem']}: {im.size}->{size} {old//1024}KB -> {len(data)//1024}KB{'' if keep else ' (kept original: new not smaller)'}")
            if apply and keep:
                open(path, "wb").write(data)


if __name__ == "__main__":
    main()
