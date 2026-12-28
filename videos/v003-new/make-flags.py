"""Draw the US and Japan flags as PNGs (public-domain geometry; drawn here, not AI-generated).
White border + soft black shadow so they read over footage.  Usage: python make-flags.py"""
import os
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "graphics")
SS = 4  # supersample


def star(d, cx, cy, r, fill):
    import math
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.382
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill)


def us(h):
    w = round(h * 1.9)
    im = Image.new("RGB", (w, h), "white"); d = ImageDraw.Draw(im)
    sh = h / 13
    for i in range(0, 13, 2):
        d.rectangle([0, round(i * sh), w, round((i + 1) * sh)], fill="#B22234")
    cw, ch = round(w * 0.76 / 1.9), round(7 * sh)
    d.rectangle([0, 0, cw, ch], fill="#3C3B6E")
    for row in range(9):
        n = 6 if row % 2 == 0 else 5
        for col in range(n):
            x = cw / 12 * (2 * col + 1 + (0 if row % 2 == 0 else 1))
            y = ch / 10 * (row + 1)
            star(d, x, y, h * 0.0616 / 2 * 1.0, "white")
    return im


def jp(h):
    w = round(h * 1.5)
    im = Image.new("RGB", (w, h), "white"); d = ImageDraw.Draw(im)
    r = h * 3 / 10
    d.ellipse([w / 2 - r, h / 2 - r, w / 2 + r, h / 2 + r], fill="#BC002D")
    return im


def framed(flag, border, shadow):
    w, h = flag.size
    W, H = w + 2 * border + 2 * shadow, h + 2 * border + 2 * shadow
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([shadow, shadow + shadow // 2, W - shadow, H - shadow + shadow // 2], fill=(0, 0, 0, 170))
    out = Image.alpha_composite(out, sh.filter(ImageFilter.GaussianBlur(shadow / 2)))
    ImageDraw.Draw(out).rectangle([shadow, shadow, W - shadow - 1, H - shadow - 1], fill="white")
    out.paste(flag, (shadow + border, shadow + border))
    return out


def save(fn, im, height_px):
    big = framed(im(height_px * SS), 5 * SS, 10 * SS)
    big = big.resize((big.width // SS, big.height // SS), Image.LANCZOS)
    big.save(os.path.join(OUT, fn)); print(fn, big.size)


os.makedirs(OUT, exist_ok=True)
save("flag-us-large.png", us, 120)
save("flag-jp-large.png", jp, 120)
save("flag-us-small.png", us, 74)
