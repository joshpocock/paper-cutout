#!/usr/bin/env python3
"""Turn your own pictures into paper cutouts: JOB/assets/cutout_NN.png plus JOB/assets/cutouts.json.

  python scripts/cutouts.py JOB --from my_cutouts/

Put any pictures in the folder (PNG or JPG). Two kinds work:
- A picture of objects on a plain white background, for example a ChatGPT image made with the
  prompts in references/chatgpt-prompts.md. The white is cut away, and a sheet with several
  objects is split into one cutout per object.
- Anything else (a screenshot, a photo with a busy background): it is kept whole, like a printed
  photo you cut out with scissors.
Every cutout gets a thin white cut line around it, the way scissors leave paper behind.
plan.py then puts one cutout on every scene, and build.py moves it on the same 16-poses-a-second
clock as everything else. Needs Pillow.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import die, job_dir, say  # noqa: E402

EXTS = (".png", ".jpg", ".jpeg", ".webp")
SMALL = 360          # the size the objects are found at
MIN_SHARE = 0.004    # pieces smaller than this share of the picture are dust, not objects
MAX_SIDE = 900       # cutouts are saved at most this big


def _background(im):
    """'1' image: True where the pixel is near white and nearly grey (a white backdrop)."""
    from PIL import ImageChops
    r, g, b = im.convert("RGB").split()
    lo = ImageChops.darker(ImageChops.darker(r, g), b)
    hi = ImageChops.lighter(ImageChops.lighter(r, g), b)
    sat = ImageChops.difference(hi, lo)
    bright = lo.point(lambda v: 255 if v > 226 else 0)
    grey = sat.point(lambda v: 255 if v < 22 else 0)
    return ImageChops.multiply(bright, grey)          # 255 = backdrop-like


def _flood_from_edges(bg):
    """Keep only the backdrop that touches the frame: white inside an object stays part of it."""
    w, h = bg.size
    px = bg.load()
    seen = bytearray(w * h)
    stack = [(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(h) for x in (0, w - 1)]
    out = bytearray(w * h)
    while stack:
        x, y = stack.pop()
        i = y * w + x
        if seen[i]:
            continue
        seen[i] = 1
        if px[x, y] < 128:
            continue
        out[i] = 1
        if x > 0: stack.append((x - 1, y))
        if x < w - 1: stack.append((x + 1, y))
        if y > 0: stack.append((x, y - 1))
        if y < h - 1: stack.append((x, y + 1))
    return out


def _components(fg, w, h):
    """Bounding boxes and masks of the connected objects in a small foreground grid."""
    label = [0] * (w * h)
    boxes = []
    n = 0
    for start in range(w * h):
        if not fg[start] or label[start]:
            continue
        n += 1
        stack, x0, y0, x1, y1, area = [start], w, h, 0, 0, 0
        label[start] = n
        while stack:
            i = stack.pop()
            x, y = i % w, i // w
            area += 1
            x0, y0, x1, y1 = min(x0, x), min(y0, y), max(x1, x), max(y1, y)
            for j in (i - 1 if x > 0 else -1, i + 1 if x < w - 1 else -1, i - w, i + w):
                if 0 <= j < w * h and fg[j] and not label[j]:
                    label[j] = n
                    stack.append(j)
        boxes.append((n, area, (x0, y0, x1 + 1, y1 + 1)))
    return label, boxes


def _close_and_fill(mask):
    """Fill white parts of an object (a white slate, a glue stick body) that the backdrop cut ate.
    Close small gaps, then fill everything the outside cannot reach. Done at quarter size for speed."""
    from PIL import Image, ImageChops, ImageFilter
    w, h = mask.size
    q = 4
    sm = mask.resize((max(1, w // q), max(1, h // q)), Image.BILINEAR).point(lambda v: 255 if v > 100 else 0)
    k = max(3, int(max(sm.size) * 0.07)) | 1
    k = min(k, 15)
    closed = sm.filter(ImageFilter.MaxFilter(k)).filter(ImageFilter.MinFilter(k))
    outside = _flood_from_edges(ImageChops.invert(closed))
    filled = Image.new("L", sm.size, 0)
    filled.putdata([0 if v else 255 for v in outside])
    big = filled.resize((w, h), Image.BILINEAR).point(lambda v: 255 if v > 128 else 0).filter(ImageFilter.MinFilter(13))
    return ImageChops.lighter(mask, big)          # the outline stays the sharp full-size one


def cut_sheet(path):
    """One picture file in, a list of RGBA cutouts out (no cut line yet)."""
    from PIL import Image
    return cut_sheet_image(Image.open(path))


def cut_sheet_image(im):
    from PIL import Image
    im = im.convert("RGBA")
    W, H = im.size
    alpha = im.split()[3]
    if alpha.getextrema()[0] < 200 and sum(alpha.histogram()[:128]) > 0.05 * W * H:
        return [im.crop(im.getbbox())]                       # already cut out
    k = SMALL / max(W, H)
    sw, sh = max(1, int(W * k)), max(1, int(H * k))
    bg = _flood_from_edges(_background(im.resize((sw, sh), Image.BILINEAR)))
    if sum(bg) < 0.08 * sw * sh:                              # no white backdrop: keep it whole, like a print
        return [im]
    fg = bytearray(1 - v for v in bg)
    label, boxes = _components(fg, sw, sh)
    full_bg = _background(im)
    out = []
    for n, area, (x0, y0, x1, y1) in sorted(boxes, key=lambda b: (b[2][1] // 40, b[2][0])):
        if area < MIN_SHARE * sw * sh:
            continue
        small = Image.new("L", (sw, sh), 0)
        small.putdata([255 if v == n else 0 for v in label])
        pad = 2
        box = (max(0, int((x0 - pad) / k)), max(0, int((y0 - pad) / k)), min(W, int((x1 + pad) / k)), min(H, int((y1 + pad) / k)))
        from PIL import ImageChops, ImageFilter
        coarse = small.filter(ImageFilter.MaxFilter(5)).resize((W, H), Image.BILINEAR).crop(box).point(lambda v: 255 if v > 60 else 0)
        solid = ImageChops.invert(full_bg.crop(box))
        mask = _close_and_fill(ImageChops.multiply(coarse, solid)).filter(ImageFilter.MedianFilter(3))
        piece = im.crop(box)
        piece.putalpha(mask)
        bb = mask.getbbox()
        if bb:
            out.append(piece.crop(bb))
    return out or [im]


def cut_line(piece, accent=None):
    """Add the white paper border scissors leave around a cutout."""
    from PIL import Image, ImageFilter
    if max(piece.size) > MAX_SIDE:
        f = MAX_SIDE / max(piece.size)
        piece = piece.resize((max(1, int(piece.width * f)), max(1, int(piece.height * f))), Image.LANCZOS)
    m = max(6, int(max(piece.size) * 0.018)) | 1
    canvas = Image.new("RGBA", (piece.width + 2 * m, piece.height + 2 * m), (0, 0, 0, 0))
    a = Image.new("L", canvas.size, 0)
    a.paste(piece.split()[3], (m, m))
    grown = a.filter(ImageFilter.MaxFilter(m if m <= 15 else 15))
    if m > 15:
        grown = grown.filter(ImageFilter.MaxFilter(m - 14 | 1))
    paper = Image.new("RGBA", canvas.size, (250, 247, 240, 255))
    paper.putalpha(grown)
    canvas.alpha_composite(paper)
    canvas.alpha_composite(piece, (m, m))
    return canvas


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("job")
    ap.add_argument("--from", dest="src", required=True, help="a folder of pictures to cut out")
    a = ap.parse_args()
    try:
        import PIL  # noqa: F401
    except ImportError:
        die("Pillow is missing. Run: pip install pillow")
    src = Path(a.src)
    files = sorted(p for p in src.iterdir() if p.suffix.lower() in EXTS) if src.is_dir() else []
    if not files:
        die("no pictures in %s (PNG, JPG or WEBP)" % src)
    assets = job_dir(a.job) / "assets"
    for old in assets.glob("cutout_*.png"):
        old.unlink()
    saved = []
    for f in files:
        pieces = cut_sheet(f)
        for p in pieces:
            name = "cutout_%02d.png" % (len(saved) + 1)
            c = cut_line(p)
            c.save(assets / name)
            saved.append({"src": name, "from": f.name, "w": c.width, "h": c.height})
        say("%s: %d cutout%s" % (f.name, len(pieces), "" if len(pieces) == 1 else "s"))
    (assets / "cutouts.json").write_text(json.dumps(saved, indent=1), encoding="utf-8")
    say("%d cutouts saved to %s" % (len(saved), assets))


if __name__ == "__main__":
    main()
