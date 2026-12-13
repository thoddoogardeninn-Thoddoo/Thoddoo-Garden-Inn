"""assets/photos/*.jpg|png  ->  assets/img/<name>-<w>.{avif,webp,jpg}  (480/960/1280 wide).
Also writes assets/img/manifest.json (name -> {w,h}) used by build.py. Skips up-to-date files."""
import json, os, glob
from PIL import Image, ImageOps
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC, OUT = os.path.join(ROOT, "assets", "photos"), os.path.join(ROOT, "assets", "img")
WIDTHS = (480, 960, 1280)
os.makedirs(OUT, exist_ok=True)
manifest = {}
for f in sorted(glob.glob(SRC + "/*.jpg") + glob.glob(SRC + "/*.jpeg") + glob.glob(SRC + "/*.png")):
    name = os.path.splitext(os.path.basename(f))[0]
    im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
    manifest[name] = {"w": im.width, "h": im.height}
    for w in WIDTHS:
        prev = WIDTHS[WIDTHS.index(w) - 1] if w != WIDTHS[0] else 0
        if w > im.width and prev >= im.width:   # keep one size at the photo's full width
            for e in ("avif", "webp", "jpg"):          # drop sizes left over from an older, larger photo
                stale = f"{OUT}/{name}-{w}.{e}"
                if os.path.exists(stale): os.remove(stale)
            continue
        tw = min(w, im.width); th = round(im.height * tw / im.width)
        paths = {e: f"{OUT}/{name}-{w}.{e}" for e in ("avif", "webp", "jpg")}
        if all(os.path.exists(p) and os.path.getmtime(p) >= os.path.getmtime(f) for p in paths.values()):
            continue
        r = im.resize((tw, th), Image.LANCZOS)
        r.save(paths["jpg"], quality=78, optimize=True, progressive=True)
        r.save(paths["webp"], quality=74, method=6)
        r.save(paths["avif"], quality=55, speed=6)
json.dump(manifest, open(os.path.join(OUT, "manifest.json"), "w"), indent=1)
print(len(manifest), "photos processed")
