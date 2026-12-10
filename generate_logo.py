from PIL import Image, ImageDraw
import math

BG_TOP = (20, 28, 46)
BG_BOTTOM = (10, 14, 24)
WAKE_COLOR = (110, 200, 255)
WAKE_COLOR_2 = (60, 130, 220)


def make_icon(size: int) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    for y in range(size):
        t = y / size
        r = int(BG_TOP[0] + (BG_BOTTOM[0] - BG_TOP[0]) * t)
        g = int(BG_TOP[1] + (BG_BOTTOM[1] - BG_TOP[1]) * t)
        b = int(BG_TOP[2] + (BG_BOTTOM[2] - BG_TOP[2]) * t)
        draw.line([(0, y), (size, y)], fill=(r, g, b, 255))

    corner_radius = int(size * 0.22)
    mask = Image.new("L", (size, size), 0)
    mdraw = ImageDraw.Draw(mask)
    mdraw.rounded_rectangle([0, 0, size - 1, size - 1], radius=corner_radius, fill=255)
    img.putalpha(mask)

    origin_x, origin_y = size * 0.28, size * 0.72
    for i, (spread, width_frac, color, alpha) in enumerate([
        (0.55, 0.045, WAKE_COLOR_2, 140),
        (0.38, 0.05, WAKE_COLOR_2, 190),
        (0.20, 0.055, WAKE_COLOR, 255),
    ]):
        end_x = size * (0.28 + 0.62)
        end_y = origin_y - size * spread
        ctrl_x = size * 0.62
        ctrl_y = origin_y - size * spread * 0.35
        points = []
        steps = 40
        for s in range(steps + 1):
            t = s / steps
            x = (1 - t) ** 2 * origin_x + 2 * (1 - t) * t * ctrl_x + t ** 2 * end_x
            y = (1 - t) ** 2 * origin_y + 2 * (1 - t) * t * ctrl_y + t ** 2 * end_y
            points.append((x, y))
        width = max(2, int(size * width_frac))
        line_img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        ldraw = ImageDraw.Draw(line_img)
        ldraw.line(points, fill=(*color, alpha), width=width, joint="curve")
        img = Image.alpha_composite(img, line_img)

    dot_r = size * 0.035
    dot_x, dot_y = size * 0.28, size * 0.72
    ddraw = ImageDraw.Draw(img)
    ddraw.ellipse([dot_x - dot_r, dot_y - dot_r, dot_x + dot_r, dot_y + dot_r], fill=(*WAKE_COLOR, 255))

    return img


from pathlib import Path

STATIC_DIR = Path(__file__).parent / "static"

sizes = [16, 32, 48, 64, 128, 192, 256, 512]
imgs = {}
for s in sizes:
    imgs[s] = make_icon(s)
    imgs[s].save(STATIC_DIR / f"icon-{s}.png")

imgs[256].save(
    STATIC_DIR / "favicon.ico",
    sizes=[(16, 16), (32, 32), (48, 48), (256, 256)],
)

print("Logo generado en static/")
