#!/usr/bin/env python3
"""Repaints the gym badges with a local ComfyUI: tools/assets/badges/<REGION>_<n>.png

    python tools/paint_badges.py --list                   # the badges and their prompts
    python tools/paint_badges.py --only KANTO_0 --only JOHTO_3   # a few, to judge the style
    python tools/paint_badges.py --all
    python tools/paint_badges.py --all --skip-existing
    python tools/paint_badges.py --only KANTO_0 --seed-offset 2  # re-roll one
    python tools/paint_badges.py --all --reprocess        # rebuild the masters from the raw renders
    python tools/paint_badges.py --preview                # contact sheet -> tools/cache/badges_preview.png
    python3 tools/gen_badges.py                           # then: masters -> badges.h (32 px and 48 px)

The shapes are the badges gen_badges.py isolates from the source sheets (SteGriff's SVGs, CC BY
3.0, and MarillTachiquin's Kalos sheet; CREDITS.md). Each one is rendered large on a plain
background and repainted by img2img with DreamShaper 8 at a moderate denoise, so the design stays
and the finish changes: enamel, polished metal, a highlight, a richer palette. The result is cut
back out with the ORIGINAL silhouette, so the painting can never grow past the badge's outline or
leave background behind, and stored as a 96 px RGBA master that gen_badges.py prefers over the
sheet when it exists.

Needs Pillow, rsvg-convert (for the SVG sheets), and ComfyUI running (default
http://127.0.0.1:8188, or --server URL) with the checkpoint below.
"""
import argparse
import io
import json
import os
import sys
import time
import urllib.parse
import urllib.request
import uuid

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_badges as G   # noqa: E402

RAW = os.path.join(HERE, "cache", "badges_raw")
SRC = os.path.join(HERE, "cache", "badges_src")
OUT = os.path.join(HERE, "assets", "badges")
PREVIEW = os.path.join(HERE, "cache", "badges_preview.png")
CKPT = "DreamShaper_8_pruned.safetensors"
SIDE = 512                 # what the badge is painted at
MASTER = 96                # what is kept: twice the 48 px win-screen badge
DENOISE = 0.42             # high enough to restyle the finish, low enough to keep the design
BG = (236, 236, 240)       # the plain card the badge sits on while it is painted

STYLE = ("a single polished enamel gym badge pin, game item icon, glossy coloured enamel, "
         "shiny metal rim with a bright specular highlight, soft shading, crisp clean edges, "
         "vibrant rich colours, centred on a plain light grey background, no text")
NEGATIVE = ("text, letters, watermark, logo, signature, frame, border, hand, person, character, "
            "blurry, noisy, dull, washed out, extra objects, background scenery, shadow on the ground")

# Words that help the model see what each shape is meant to be; the shape itself does the rest.
HINTS = {
    "KANTO": ["grey stone octagon gem", "blue water drop", "golden sun with an orange centre",
              "rainbow flower with eight petals", "pink heart", "golden ring disc",
              "red flame crest", "green leaf branch"],
    "JOHTO": ["pale silver wing", "red ladybug disc with black spots", "yellow diamond in a silver frame",
              "dark blue round crest", "brown fist", "silver blue octagon gem",
              "teal hexagon with a snowflake", "black dragon head with red eyes"],
    "HOENN": ["brown and silver stone crest", "green triangles in a diamond", "orange squares in a silver diamond",
              "blue flame inside a silver ring", "purple three-lobed emblem", "silver wings with gold feathers",
              "blue ice mountain crystal", "gold and silver bell"],
    "SINNOH": ["gold zigzag block", "blue circle with an orange dot", "gold round target with a pin",
               "red flame ribbon", "silver chain of two rings", "mint green curved blade",
               "magenta heart with a drop", "three pale blue drops"],
    "UNOVA": ["thin gold diamond with red and green gems", "purple bar in a gold frame",
              "green leaf in a gold outline", "gold lightning bolt", "gold rectangle with a brown stripe",
              "turquoise feather in gold", "silver arrowhead in gold", "black star with a red gem"],
    "KALOS": ["red clay pot with yellow spots", "brown and cream stepped blocks", "red orange block with a gold rim",
              "teal leaf with a golden plant", "gold lightning burst on a yellow triangle",
              "pink and gold fan", "gold swirl with purple orbs", "gold hexagon with a blue crystal"],
}


def badges():
    """[(name, region index, slot, prompt, seed)] for every region that has a sheet."""
    out = []
    for ri, region in enumerate(G.REGIONS):
        key = region.upper()
        if key not in HINTS:
            continue
        for i in range(8):
            out.append(("%s_%d" % (key, i), ri, i, "%s, %s" % (HINTS[key][i], STYLE), 12000 + ri * 100 + i))
    return out


_sheets = {}


def sheet(region):
    """(w, h, ch, rows, [(box, owner)]) for a region, rendered once."""
    if region not in _sheets:
        src = G.source_for(region)
        if src is None:
            raise SystemExit("no badge sheet for %s" % region)
        _sheets[region] = G.render(src, os.path.join(HERE, "_badge_render_%s.png" % region.lower()))
        tmp = os.path.join(HERE, "_badge_render_%s.png" % region.lower())
        if os.path.exists(tmp):
            os.remove(tmp)
    return _sheets[region]


def isolated(region, slot, side):
    """The badge alone as an RGBA image side x side, centred, with its own alpha (no neighbours)."""
    w, h, ch, rows, boxes = sheet(region)
    (x0, x1, y0, y1), owner = boxes[slot]
    bw, bh = x1 - x0, y1 - y0
    im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    px = im.load()
    for y in range(y0, y1):
        line = rows[y]
        for x in range(x0, x1):
            if not owner(x, y):
                continue
            a = line[x * ch + 3] if ch == 4 else 255
            if a:
                px[x - x0, y - y0] = (line[x * ch], line[x * ch + 1], line[x * ch + 2], a)
    big = max(bw, bh)
    sq = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    sq.paste(im, ((big - bw) // 2, (big - bh) // 2))
    return sq.resize((side, side), Image.LANCZOS)


def workflow(pos, seed, init_image):
    return {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CKPT}},
        "2": {"class_type": "CLIPTextEncode", "inputs": {"text": pos, "clip": ["1", 1]}},
        "3": {"class_type": "CLIPTextEncode", "inputs": {"text": NEGATIVE, "clip": ["1", 1]}},
        "8": {"class_type": "LoadImage", "inputs": {"image": init_image}},
        "4": {"class_type": "VAEEncode", "inputs": {"pixels": ["8", 0], "vae": ["1", 2]}},
        "5": {"class_type": "KSampler", "inputs": {
            "seed": seed, "steps": 30, "cfg": 7.0, "sampler_name": "dpmpp_2m", "scheduler": "karras",
            "denoise": DENOISE, "model": ["1", 0], "positive": ["2", 0], "negative": ["3", 0],
            "latent_image": ["4", 0]}},
        "6": {"class_type": "VAEDecode", "inputs": {"samples": ["5", 0], "vae": ["1", 2]}},
        "7": {"class_type": "SaveImage", "inputs": {"filename_prefix": "tamapoke_badge", "images": ["6", 0]}},
    }


def http_json(url, data=None):
    req = urllib.request.Request(url, data=None if data is None else json.dumps(data).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def upload(server, png_bytes, name):
    boundary = uuid.uuid4().hex
    body = (("--%s\r\nContent-Disposition: form-data; name=\"image\"; filename=\"%s\"\r\n"
             "Content-Type: image/png\r\n\r\n" % (boundary, name)).encode() + png_bytes
            + ("\r\n--%s\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue"
               "\r\n--%s--\r\n" % (boundary, boundary)).encode())
    req = urllib.request.Request(server + "/upload/image", data=body,
                                 headers={"Content-Type": "multipart/form-data; boundary=" + boundary})
    with urllib.request.urlopen(req, timeout=60) as r:
        res = json.loads(r.read().decode("utf-8"))
    return (res.get("subfolder") + "/" if res.get("subfolder") else "") + res["name"]


def render(server, pos, seed, init_image):
    q = http_json(server + "/prompt", {"prompt": workflow(pos, seed, init_image), "client_id": "tamapoke-badges"})
    pid = q["prompt_id"]
    for _ in range(600):
        time.sleep(1.0)
        hist = http_json(server + "/history/" + pid)
        if pid in hist and hist[pid].get("outputs"):
            for node in hist[pid]["outputs"].values():
                for img in node.get("images", []):
                    qs = urllib.parse.urlencode({"filename": img["filename"], "subfolder": img.get("subfolder", ""),
                                                 "type": img.get("type", "output")})
                    with urllib.request.urlopen(server + "/view?" + qs, timeout=60) as r:
                        return r.read()
    raise RuntimeError("ComfyUI did not finish in time")


def master_from(raw_path, src_rgba):
    """The painted render cut back to the source silhouette, shrunk to MASTER px, with a 1 px dark
    rim so the badge reads on both the light card and the dark night screens."""
    paint = Image.open(raw_path).convert("RGB").resize((SIDE, SIDE), Image.LANCZOS)
    alpha = src_rgba.split()[3]
    out = Image.new("RGBA", (SIDE, SIDE), (0, 0, 0, 0))
    out.paste(paint, (0, 0), alpha)
    out = out.resize((MASTER, MASTER), Image.LANCZOS)
    a = out.split()[3].point(lambda v: 255 if v >= 110 else 0)
    rim = a.filter(ImageFilter.MaxFilter(3))
    edge = Image.new("RGBA", out.size, (34, 30, 40, 255))
    final = Image.new("RGBA", out.size, (0, 0, 0, 0))
    final.paste(edge, (0, 0), rim)
    solid = out.copy()
    solid.putalpha(a)
    final.alpha_composite(solid)
    return final


def preview():
    names = [b[0] for b in badges()]
    have = [(n, os.path.join(OUT, n + ".png")) for n in names if os.path.exists(os.path.join(OUT, n + ".png"))]
    if not have:
        print("nothing to preview yet")
        return 1
    c, cols = 96, 8
    rows_n = (len(have) + cols - 1) // cols
    sh = Image.new("RGB", (cols * (c * 2 + 12) + 12, rows_n * (c + 24) + 12), (242, 239, 225))
    d = ImageDraw.Draw(sh)
    night = (20, 24, 40)
    for k, (n, p) in enumerate(have):
        im = Image.open(p).convert("RGBA")
        x, y = 12 + (k % cols) * (c * 2 + 12), 12 + (k // cols) * (c + 24)
        d.rectangle((x + c, y, x + 2 * c - 1, y + c - 1), fill=night)
        sh.paste(im, (x, y), im)
        sh.paste(im, (x + c, y), im)
        d.text((x, y + c + 4), n, fill=(42, 42, 54))
    os.makedirs(os.path.dirname(PREVIEW), exist_ok=True)
    sh.save(PREVIEW)
    print("preview ->", os.path.relpath(PREVIEW, HERE))
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--server", default="http://127.0.0.1:8188")
    ap.add_argument("--only", action="append", help="a badge, e.g. KANTO_0 (repeatable)")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--skip-existing", action="store_true")
    ap.add_argument("--seed-offset", type=int, default=0)
    ap.add_argument("--reprocess", action="store_true", help="rebuild the masters from the raw renders")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--preview", action="store_true")
    a = ap.parse_args()
    if a.list:
        for name, ri, slot, pos, seed in badges():
            print("%-9s seed %d  %s" % (name, seed, pos.split(", ")[0]))
        return 0
    if a.preview:
        return preview()
    only = set(x.upper() for x in (a.only or []))
    jobs = [b for b in badges() if a.all or b[0] in only]
    if not jobs:
        print("nothing selected: use --only NAME or --all (--list shows the names)")
        return 1
    for d in (RAW, SRC, OUT):
        os.makedirs(d, exist_ok=True)
    for name, ri, slot, pos, seed in jobs:
        out = os.path.join(OUT, name + ".png")
        if a.skip_existing and os.path.exists(out):
            print("skip", name)
            continue
        src = isolated(G.REGIONS[ri], slot, SIDE)
        src.save(os.path.join(SRC, name + ".png"))
        raw = os.path.join(RAW, name + ".png")
        if not a.reprocess:
            card = Image.new("RGB", (SIDE, SIDE), BG)
            card.paste(src, (0, 0), src)
            buf = io.BytesIO()
            card.save(buf, "PNG")
            init = upload(a.server, buf.getvalue(), "tamapoke_badge_init.png")
            print("paint %-9s seed %d ..." % (name, seed + a.seed_offset), flush=True)
            png = render(a.server, pos, seed + a.seed_offset, init)
            Image.open(io.BytesIO(png)).verify()
            with open(raw, "wb") as f:
                f.write(png)
        if not os.path.exists(raw):
            print("skip %s: no raw render" % name)
            continue
        master_from(raw, src).save(out, optimize=True)
        print("  ->", os.path.relpath(out, HERE))
    print("next: python tools/paint_badges.py --preview, then python3 tools/gen_badges.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
