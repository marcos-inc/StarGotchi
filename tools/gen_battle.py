#!/usr/bin/env python3
"""Paints the battle backgrounds with a local ComfyUI: tools/backs/*.png

    python tools/gen_battle.py --list                  # every scene, its seed and prompt
    python tools/gen_battle.py --only BEACH            # one scene (the day; NIGHT follows it)
    python tools/gen_battle.py --only "ARENA FIRE"
    python tools/gen_battle.py --all
    python tools/gen_battle.py --all --skip-existing
    python tools/gen_battle.py --only BEACH --seed-offset 3    # re-roll one you did not like
    python tools/gen_battle.py --all --reprocess       # re-crop from the raw renders, no ComfyUI
    python tools/gen_battle.py --preview               # contact sheet of tools/backs/ -> tools/cache/
    python tools/gen_battle.py --preview --mock-sprites  # ... with the creatures' feet and HP plates marked
    python tools/gen_battle.py --preview --mock-sprites --raw   # ... of the 2x raw renders instead
    python3 tools/gen_backs.py                         # then: the PNGs -> backs.h (flash)

Original art, made here, the same way as the region landscapes (gen_scenery.py): DreamShaper 8
(Stable Diffusion 1.5, CreativeML Open RAIL-M) through the ComfyUI HTTP API, fixed seeds so a run
can be repeated, and prompts that name no Pokemon, no characters and no places from the games.
It replaces the twelve route scenes of unknown provenance (CREDITS.md) and the code-drawn gym
arenas of tools/gen_arenas.py.

What the battle screen needs from a picture (drawBattleBack() / btlSide() in StarGotchi.ino):
the scene is 240x112, drawn at twice the size from y=30, so all of it shows between the top of
the round panel and the move grid at y=254. The FOE stands with its feet about 55 rows down and
two thirds of the way across, the PLAYER's creature with its feet on the bottom edge, a quarter
of the way across. So every prompt asks for a wide side view with open, flat ground in the
middle and the foreground and the busy things pushed to the edges and the horizon, and
--mock-sprites lets you check those spots stayed clear.

NIGHT is not a second roll of the dice: it is the day render repainted (img2img, denoise
NIGHT_DENOISE) with night lighting, so day and night are the same place. Arenas are indoors and
have one picture each. GRAVEYARD, FOREST and VOLCANO are new: gen_backs.py picks them up when
they exist (ghosts fought in the forest, volcano borrowed the cave).

Needs Pillow, and ComfyUI running (default http://127.0.0.1:8188, or --server URL) with the
checkpoint below in models/checkpoints/.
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

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "cache", "battle_raw")
OUT = os.path.join(HERE, "backs")
PREVIEW = os.path.join(HERE, "cache", "battle_preview.png")
CKPT = "DreamShaper_8_pruned.safetensors"
W, H = 768, 512                      # what SD 1.5 renders well; cropped to the battle band below
OUT_W, OUT_H = 240, 112              # tools/gen_backs.py and drawBack() expect exactly this
COLORS = 64                          # gen_backs.py allows 256; 64 keeps gradients and the flash small
NIGHT_DENOISE = 0.55                 # how far the night repaint may move away from the day picture
NIGHT_GRADE = (0.30, 0.38, 0.62)     # the day picture is darkened to this blue before the repaint:
                                     # img2img keeps the lighting of its input, so a bright day stays day

STYLE = ("16-bit pixel art video game battle background, wide side view, flat open ground in the "
         "middle and the foreground, empty centre, details at the edges and on the horizon, "
         "clean shapes, limited palette, no characters, no people, no animals, no text")
NEGATIVE = ("people, person, character, animal, creature, monster, text, letters, watermark, logo, "
            "signature, frame, border, user interface, health bar, blurry, photo, realistic, ugly, "
            "deformed, noise, cluttered foreground, object in the centre")
NIGHT = ("night, deep blue sky with stars, moonlight, cool blue shadows, a few soft glowing lights, "
         "calm")
DAY = "bright day, soft clouds, clear light"

# name -> (scene words, vertical anchor of the crop: 0 = keep the top of the render, 1 = the bottom)
# Route scenes get a NIGHT twin; the file names are what tools/gen_backs.py reads.
ROUTES = [
    ("TALL GRASS", "a grassy meadow clearing, short grass field, a few wild flowers, round bushes "
                   "and trees far away on rolling hills", 0.7),
    ("BEACH",      "a sandy beach, calm turquoise sea on the horizon, gentle surf line, a few shells "
                   "and rocks at the sides", 0.65),
    ("FOREST",     "a clearing in a deep green forest, a mossy dirt floor, tall tree trunks at the "
                   "left and right edges, ferns, light between the leaves", 0.7),
    ("VOLCANO",    "a rocky volcanic plateau, dark basalt ground with glowing cracks, a smoking "
                   "volcano on the horizon, red and orange sky", 0.65),
    ("MOUNTAIN",   "a high rocky mountain ledge, flat stone ground, cliffs at the sides, distant "
                   "peaks and valleys below", 0.65),
    ("SNOW",       "a snowy field, flat smooth snow, snow covered pine trees at the edges, icy "
                   "mountains far away", 0.7),
    ("GRAVEYARD",  "an old misty graveyard, a flat grassy path, crooked tombstones and bare trees at "
                   "the edges, an iron fence and a ruined chapel on the horizon, purple sky", 0.65),
]

# Gym arenas: one per leader type group (battleArena() in StarGotchi.ino), indoors, no night.
# The arena's own words go first: CLIP reads 77 tokens per chunk and weighs the start most, and with
# the long shared description in front, every arena came out as the same green football pitch.
ARENA_SCENE = ("%s, 1990s anime cel animation background art, a big open-air battle stadium, a flat "
               "battle field in the foreground with white boundary lines, tiered spectator stands with "
               "a blurred crowd, tall floodlight towers, painted flat colours, bold clean shapes")
ARENA_STYLE = ("retro hand-painted anime backdrop, warm afternoon light, soft painted sky with clouds, "
               "no characters in the foreground, no people on the field, no animals, no text")
ARENAS = [
    ("ROCK",     "a rock stadium with an empty dusty brown dirt battle field scattered with grey boulders at the edges, rocky cliffs behind the stands", 0.72),
    ("WATER",    "a sparkling blue pool for a field with floating white platforms, a dome of glass above", 0.72),
    ("ELECTRIC", "an electric stadium with an empty grey steel plate battle field painted with yellow and black hazard stripes, giant yellow lightning bolt signs on the stands, bright spotlights", 0.72),
    ("GRASS",    "a bright green lawn field bordered by flower beds, trees and a greenhouse dome behind", 0.72),
    ("FIRE",     "a fire stadium with an empty dark red volcanic rock battle field, flaming braziers along the stands, red banners, orange evening sky", 0.72),
    ("GHOST",    "a haunted stadium at dusk with an empty dark purple stone battle field, old gothic stone stands, purple mist, candles, a crescent moon", 0.72),
    ("ICE",      "an ice stadium with an empty frozen pale blue ice rink battle field, snowy stands full of a blurred crowd, icicles hanging from the roof, a pale winter sky", 0.72),
    ("DRAGON",   "a dragon stadium with an empty white marble battle field, tall marble pillars and big red dragon banners around the stands", 0.72),
]

# re-rolls kept after a look at a batch: file name -> seed added (a day re-roll moves its NIGHT too).
RE_ROLL = {"BEACH": 1, "MOUNTAIN": 3, "SNOW": 2, "GRAVEYARD": 1,
           "ARENA ROCK": 1, "ARENA WATER": 1, "ARENA ELECTRIC": 1, "ARENA GRASS": 3,
           "ARENA FIRE": 2, "ARENA GHOST": 2, "ARENA ICE": 2, "ARENA DRAGON": 1}


def scenes():
    """[(file name, prompt, crop anchor, seed, night_of)]; night_of is the day scene a NIGHT repaints."""
    out = []
    for i, (name, words, anchor) in enumerate(ROUTES):
        seed = 9100 + i * 10 + RE_ROLL.get(name, 0)
        out.append((name, "%s, %s, %s" % (words, DAY, STYLE), anchor, seed, None))
        out.append((name + " NIGHT", "%s, %s, %s" % (words, NIGHT, STYLE), anchor,
                    seed + 1 + RE_ROLL.get(name + " NIGHT", 0), name))
    for i, (key, words, anchor) in enumerate(ARENAS):
        name = "ARENA " + key
        out.append((name, "%s, %s" % (ARENA_SCENE % words, ARENA_STYLE),
                    anchor, 9300 + i * 10 + RE_ROLL.get(name, 0), None))
    return out


def workflow(pos, seed, init_image=None):
    """txt2img, or img2img over an image already uploaded to ComfyUI when init_image is given."""
    g = {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CKPT}},
        "2": {"class_type": "CLIPTextEncode", "inputs": {"text": pos, "clip": ["1", 1]}},
        "3": {"class_type": "CLIPTextEncode", "inputs": {"text": NEGATIVE, "clip": ["1", 1]}},
        "5": {"class_type": "KSampler", "inputs": {
            "seed": seed, "steps": 28, "cfg": 7.0, "sampler_name": "dpmpp_2m", "scheduler": "karras",
            "denoise": 1.0, "model": ["1", 0], "positive": ["2", 0], "negative": ["3", 0],
            "latent_image": ["4", 0]}},
        "6": {"class_type": "VAEDecode", "inputs": {"samples": ["5", 0], "vae": ["1", 2]}},
        "7": {"class_type": "SaveImage", "inputs": {"filename_prefix": "tamapoke_battle", "images": ["6", 0]}},
    }
    if init_image is None:
        g["4"] = {"class_type": "EmptyLatentImage", "inputs": {"width": W, "height": H, "batch_size": 1}}
    else:
        g["8"] = {"class_type": "LoadImage", "inputs": {"image": init_image}}
        g["4"] = {"class_type": "VAEEncode", "inputs": {"pixels": ["8", 0], "vae": ["1", 2]}}
        g["5"]["inputs"]["denoise"] = NIGHT_DENOISE
    return g


def http_json(url, data=None):
    req = urllib.request.Request(url, data=None if data is None else json.dumps(data).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def upload(server, png_bytes, name):
    """Puts an image in ComfyUI's input folder (POST /upload/image) and returns the name to load."""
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


def render(server, pos, seed, init_image=None):
    """Queues one image and returns its PNG bytes."""
    q = http_json(server + "/prompt", {"prompt": workflow(pos, seed, init_image), "client_id": "tamapoke-battle"})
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


def night_grade(png_bytes):
    """The day render darkened and tinted blue, as PNG bytes: the starting point of its NIGHT."""
    im = Image.open(io.BytesIO(png_bytes)).convert("RGB")
    r, g, b = im.split()
    im = Image.merge("RGB", [ch.point(lambda v, k=k: int(v * k)) for ch, k in zip((r, g, b), NIGHT_GRADE)])
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return buf.getvalue()


def raw_name(name):
    return os.path.join(RAW, name.replace(" ", "_") + ".png")


def crop_band(im, anchor):
    """The battle band (240:112) out of the render, as wide as it is, at the given height."""
    bh = int(round(im.width * OUT_H / OUT_W))
    top = int(round((im.height - bh) * min(1.0, max(0.0, anchor))))
    return im.crop((0, top, im.width, top + bh))


def to_back(raw_path, out_path, anchor):
    """Crop, shrink to 240x112, quantize, and save as plain RGB: gen_backs.py reads 8-bit channels
    and treats the first three of each pixel as colour, so a palette PNG would be misread."""
    im = crop_band(Image.open(raw_path).convert("RGB"), anchor).resize((OUT_W, OUT_H), Image.LANCZOS)
    im = im.quantize(colors=COLORS, method=Image.MEDIANCUT, dither=Image.NONE).convert("RGB")
    im.save(out_path, optimize=True)


# Where the battle screen draws over the picture, in picture pixels (StarGotchi.ino, btlSide calls:
# screen x = picture x * 2 - 7, screen y = picture y * 2 + 30). Plates are the name/HP boxes, feet where each creature stands.
FOE_FEET = (165, 55)
YOU_FEET = (53, 108)
FOE_PLATE = (40, 22, 135, 56)
YOU_PLATE = (124, 76, 219, 110)


def preview(mock, raw=False):
    names = [s[0] for s in scenes()]
    paths = [(n, raw_name(n) if raw else os.path.join(OUT, n + ".png")) for n in names]
    have = [(n, p) for n, p in paths if os.path.exists(p)]
    if not have:
        print("nothing to preview yet")
        return 1
    sc = 2
    cw, ch, cols = OUT_W * sc, OUT_H * sc, 2
    rows = (len(have) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (cw + 8) + 8, rows * (ch + 24) + 8), (30, 30, 36))
    d = ImageDraw.Draw(sheet)
    for k, (n, p) in enumerate(have):
        im = Image.open(p).convert("RGB")
        if raw:
            anchor = next(s[2] for s in scenes() if s[0] == n)
            im = crop_band(im, anchor)
        im = im.resize((cw, ch), Image.LANCZOS if raw else Image.NEAREST)
        x, y = 8 + (k % cols) * (cw + 8), 8 + (k // cols) * (ch + 24)
        sheet.paste(im, (x, y))
        if mock:
            for (fx, fy), r in ((FOE_FEET, 26), (YOU_FEET, 34)):
                cx, cy = x + fx * sc, y + fy * sc
                d.ellipse((cx - r * 2, cy - r * 4, cx + r * 2, cy), outline=(255, 64, 64), width=2)
            for bx0, by0, bx1, by1 in (FOE_PLATE, YOU_PLATE):
                d.rectangle((x + bx0 * sc, y + by0 * sc, x + bx1 * sc, y + by1 * sc), outline=(255, 255, 255), width=2)
        d.text((x, y + ch + 4), n, fill=(230, 230, 230))
    os.makedirs(os.path.dirname(PREVIEW), exist_ok=True)
    sheet.save(PREVIEW)
    print("preview ->", os.path.relpath(PREVIEW, HERE))
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--server", default="http://127.0.0.1:8188")
    ap.add_argument("--only", help='one scene by file name, e.g. BEACH or "ARENA FIRE" (a day scene brings its NIGHT)')
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--skip-existing", action="store_true")
    ap.add_argument("--seed-offset", type=int, default=0, help="re-roll: added to every seed")
    ap.add_argument("--reprocess", action="store_true", help="rebuild the PNGs from the raw renders, no ComfyUI")
    ap.add_argument("--list", action="store_true", help="print the scenes, seeds and prompts")
    ap.add_argument("--preview", action="store_true", help="contact sheet of tools/backs/")
    ap.add_argument("--mock-sprites", action="store_true", help="with --preview: mark the feet and the HP plates")
    ap.add_argument("--raw", action="store_true", help="with --preview: show the raw renders, cropped, at 2x")
    a = ap.parse_args()
    if a.list:
        for name, pos, anchor, seed, night_of in scenes():
            print("%-16s seed %d  anchor %.2f%s\n    %s" % (name, seed, anchor,
                  "  (img2img over %s)" % night_of if night_of else "", pos))
        return 0
    if a.preview:
        return preview(a.mock_sprites, a.raw)
    only = a.only.upper() if a.only else None
    jobs = [s for s in scenes() if a.all or s[0] == only or s[4] == only]
    if not jobs:
        print("nothing selected: use --only NAME or --all (--list shows the names)")
        return 1
    os.makedirs(RAW, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    for name, pos, anchor, seed, night_of in jobs:
        out = os.path.join(OUT, name + ".png")
        if a.skip_existing and os.path.exists(out):
            print("skip", name)
            continue
        raw = raw_name(name)
        if not a.reprocess:
            init = None
            if night_of:
                day_raw = raw_name(night_of)
                if not os.path.exists(day_raw):
                    print("skip %s: render %s first" % (name, night_of))
                    continue
                with open(day_raw, "rb") as f:
                    init = upload(a.server, night_grade(f.read()), "tamapoke_battle_init.png")
            print("render %-16s seed %d%s ..." % (name, seed + a.seed_offset, " (night of the day picture)" if init else ""), flush=True)
            png = render(a.server, pos, seed + a.seed_offset, init)
            Image.open(io.BytesIO(png)).verify()
            with open(raw, "wb") as f:
                f.write(png)
        if not os.path.exists(raw):
            print("skip %s: no raw render in %s" % (name, os.path.relpath(RAW, HERE)))
            continue
        to_back(raw, out, anchor)
        print("  ->", os.path.relpath(out, HERE), os.path.getsize(out), "bytes")
    print("next: python3 tools/gen_battle.py --preview --mock-sprites, then python3 tools/gen_backs.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
