#!/usr/bin/env python3
"""Build "Mystery Gallery.html" from template.html: embeds Wyatt's pictures from art/ (as webp)
and copies in the game kit. Run:  python3 /mnt/project-files/whats-this/build.py"""
import base64, io, json, pathlib, subprocess, sys
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent
ART = HERE / "art"
def enc(path, size, q=80):
    im = Image.open(path).convert("RGBA"); im.thumbnail((size, size))
    b = io.BytesIO(); im.save(b, "WEBP", quality=q, method=6)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()
imgs = {}
for sub in ("animals", "veg", "silly"):
    for f in sorted((ART / sub).glob("*.png")):
        if f.stem == "Tung Tung Tung Sahur":
            continue  # the cut-out version is used instead
        imgs[f.stem.replace(" cutout", "")] = enc(f, 420)
def flat(path, size, q=82):
    # illusions get a solid white background (some have see-through parts)
    im = Image.open(path).convert("RGBA"); im.thumbnail((size, size))
    bg = Image.new("RGB", im.size, "white"); bg.paste(im, (0, 0), im)
    out = io.BytesIO(); bg.save(out, "WEBP", quality=q, method=6)
    return "data:image/webp;base64," + base64.b64encode(out.getvalue()).decode()
for f in sorted((ART / "illusions").iterdir()):
    imgs["ill:" + f.stem] = flat(f, 900)
t = (HERE / "template.html").read_text(encoding="utf-8")
t = t.replace("/*WT_IMGS*/{}", json.dumps(imgs))
out = HERE / "Mystery Gallery.html"
out.write_text(t, encoding="utf-8")
subprocess.run([sys.executable, str(HERE.parent / "game-kit" / "update-kit.py"), "--no-words", str(out)], check=True)
print(out, out.stat().st_size // 1024, "KB")
