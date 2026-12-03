"""Draws Pocketday's blue rupee app icon and black splash screens into the Android project."""
import glob
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

RES = "android/app/src/main/res"
FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
]
FONT = next((f for f in FONT_CANDIDATES if os.path.exists(f)), None)
BLUE = (61, 139, 255, 255)


def icon(n, adaptive=False, round_=False):
    s = n * 4
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0) if adaptive else (0, 0, 0, 255))
    c = s // 2
    r = int(s * (0.26 if adaptive else 0.34))
    glow = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse(
        [c - r * 1.25, c - r * 1.25, c + r * 1.25, c + r * 1.25], fill=(61, 139, 255, 150)
    )
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(s * 0.05)))
    d = ImageDraw.Draw(im)
    d.ellipse([c - r, c - r, c + r, c + r], fill=BLUE)
    font = ImageFont.truetype(FONT, int(r * 1.15)) if FONT else ImageFont.load_default()
    d.text((c, c), "₹", font=font, fill=(0, 0, 0, 255), anchor="mm")
    im = im.resize((n, n), Image.LANCZOS)
    if round_:
        mask = Image.new("L", (n, n), 0)
        ImageDraw.Draw(mask).ellipse([0, 0, n - 1, n - 1], fill=255)
        out = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        out.paste(im, (0, 0), mask)
        im = out
    return im


sizes = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
for name, n in sizes.items():
    folder = f"{RES}/mipmap-{name}"
    os.makedirs(folder, exist_ok=True)
    icon(n).save(f"{folder}/ic_launcher.png")
    icon(n, round_=True).save(f"{folder}/ic_launcher_round.png")
    icon(int(n * 108 / 48), adaptive=True).save(f"{folder}/ic_launcher_foreground.png")

with open(f"{RES}/values/ic_launcher_background.xml", "w") as f:
    f.write(
        '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n'
        '    <color name="ic_launcher_background">#000000</color>\n</resources>\n'
    )

big = icon(512).convert("RGB")
for path in glob.glob(f"{RES}/drawable*/splash.png"):
    w, h = Image.open(path).size
    bg = Image.new("RGB", (w, h), "#000000")
    side = int(min(w, h) * 0.28)
    bg.paste(big.resize((side, side)), ((w - side) // 2, (h - side) // 2))
    bg.save(path)

print("Icons and splash screens ready")
