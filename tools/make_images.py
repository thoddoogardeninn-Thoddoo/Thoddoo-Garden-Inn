"""assets/photos/*.jpg|png  ->  assets/img/<name>-<w>.{avif,webp,jpg}  (480/960/1280 wide).
Also writes assets/img/manifest.json (name -> {w,h}) used by build.py. Skips up-to-date files."""
import json, os, glob
from PIL import Image, ImageOps, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC, OUT = os.path.join(ROOT, "assets", "photos"), os.path.join(ROOT, "assets", "img")
WIDTHS = (480, 960, 1280)
# full-width photos (page banners, "Book direct" bands, desktop hero): also made 1920 wide, upscaled carefully
WIDE = {"garden-veranda", "garden-terrace-umbrella", "island-jetski-aerial", "island-palm-avenue", "beach-two-palms-reef",
        "garden-entrance", "beach-aerial-palms", "room-enjoy", "room-hearts", "beach-aerial", "garden-entrance-night", "room-welcome"}
def sharpen(img, scale):
    """Restore crispness lost in resizing: stronger after an upscale, gentle after a downscale."""
    if scale > 1.02: return img.filter(ImageFilter.UnsharpMask(radius=1.6, percent=85, threshold=2))
    return img.filter(ImageFilter.UnsharpMask(radius=0.9, percent=55, threshold=2))
os.makedirs(OUT, exist_ok=True)
manifest = {}
for f in sorted(glob.glob(SRC + "/*.jpg") + glob.glob(SRC + "/*.jpeg") + glob.glob(SRC + "/*.png")):
    name = os.path.splitext(os.path.basename(f))[0]
    im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
    manifest[name] = {"w": im.width, "h": im.height}
    for w in WIDTHS + ((1920,) if name in WIDE else ()):
        if w == 1920:
            paths = {e: f"{OUT}/{name}-1920.{e}" for e in ("avif", "webp", "jpg")}
            if not all(os.path.exists(p) and os.path.getmtime(p) >= os.path.getmtime(f) for p in paths.values()):
                th = round(im.height * 1920 / im.width)
                r = sharpen(im.resize((1920, th), Image.LANCZOS), 1920 / im.width)
                r.save(paths["jpg"], quality=82, optimize=True, progressive=True)
                r.save(paths["webp"], quality=78, method=6)
                r.save(paths["avif"], quality=58, speed=6)
            continue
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
        r = sharpen(im.resize((tw, th), Image.LANCZOS) if tw != im.width else im, tw / im.width)
        r.save(paths["jpg"], quality=80, optimize=True, progressive=True)
        r.save(paths["webp"], quality=76, method=6)
        r.save(paths["avif"], quality=54, speed=6)
json.dump(manifest, open(os.path.join(OUT, "manifest.json"), "w"), indent=1)
print(len(manifest), "photos processed")
