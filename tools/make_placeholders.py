"""Creates clearly-labelled PLACEHOLDER photos in assets/photos/.
Replace any file with the real photo (same name, .jpg) and run `python3 build.py`.
Only writes a file if it does not exist yet, so real photos are never overwritten."""
import json, os, random, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "photos")
PH = json.load(open(os.path.join(ROOT, "content", "photos.json")))
FONT = os.path.join(ROOT, "assets", "fonts")
PALETTES = [((18,58,42),(63,120,88)), ((31,77,58),(170,195,150)), ((166,75,42),(236,190,150)),
            ((22,66,60),(120,170,160)), ((74,92,48),(196,206,150))]
def leaf(d, cx, cy, size, ang, col):
    import math
    pts = []
    for i in range(0, 41):
        t = i / 40 * math.pi
        x = math.sin(t) * size * 0.32
        y = -math.cos(t) * size * 0.5
        pts.append((x, y))
    pts2 = [(-x, y) for x, y in reversed(pts)]
    poly = pts + pts2
    ca, sa = math.cos(ang), math.sin(ang)
    d.polygon([(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in poly], fill=col)
def make(name, label, idx, w=1600, h=1067):
    path = os.path.join(OUT, name + ".jpg")
    if os.path.exists(path): return
    rnd = random.Random(name)
    c1, c2 = PALETTES[idx % len(PALETTES)]
    img = Image.new("RGB", (w, h), c1)
    px = ImageDraw.Draw(img)
    for y in range(h):  # vertical gradient
        t = y / h
        px.line([(0, y), (w, y)], fill=tuple(int(c1[i] * (1 - t) + c2[i] * t) for i in range(3)))
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for _ in range(26):
        leaf(d, rnd.randint(0, w), rnd.randint(0, h), rnd.randint(160, 520), rnd.uniform(0, 6.28),
             (255, 255, 255, rnd.randint(14, 34)))
    img = Image.alpha_composite(img.convert("RGBA"), lay.filter(ImageFilter.GaussianBlur(1.2))).convert("RGB")
    d = ImageDraw.Draw(img)
    try:
        big = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 58)
        small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 30)
    except OSError:
        big = small = ImageFont.load_default()
    if name.startswith("hero"):   # keep the centre free for the headline: small tag at the top
        tw = d.textlength("PHOTO/VIDEO NEEDED: " + name + ".jpg", font=small); d.rounded_rectangle((w*0.5-tw/2-30, 120, w*0.5+tw/2+30, 200), 30, fill=(251, 247, 238))
        d.text((w/2, 160), "PHOTO/VIDEO NEEDED: " + name + ".jpg", fill=(166, 75, 42), font=small, anchor="mm")
    else:
        d.rounded_rectangle((w*0.08, h*0.36, w*0.92, h*0.64), 36, fill=(251, 247, 238))
        d.text((w/2, h*0.46), "PHOTO NEEDED", fill=(166, 75, 42), font=small, anchor="mm")
        d.text((w/2, h*0.54), label, fill=(18, 58, 42), font=big, anchor="mm")
        d.text((w/2, h*0.6), name + ".jpg", fill=(90, 100, 92), font=small, anchor="mm")
    img.save(path, quality=88)
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for i, p in enumerate(PH["photos"]):
        make(p["id"], p["label"], i)
    # hero posters (tall + wide)
    for name, (w, h), label in (("hero-poster-wide", (1920, 1080), "Hero video poster (wide)"),
                                ("hero-poster-tall", (1080, 1920), "Hero video poster (tall)")):
        make(name, label, 0, w, h)
    print("placeholders ready")
