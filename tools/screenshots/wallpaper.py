"""Draws the wallpaper behind the screenshots: the KosmicApps planet, in the site's colours.

It's our own picture, so there's no licence to worry about, and it has enough colour in it
for the apps' frosted glass to show.

    python3 -I wallpaper.py out.png [--size 3840x2400]
"""
import argparse

import numpy as np
from PIL import Image, ImageFilter


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("target")
    parser.add_argument("--size", default="3840x2400")
    options = parser.parse_args()
    w, h = map(int, options.size.split("x"))
    rng = np.random.default_rng(7)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = x / h, y / h  # Both in picture heights, so circles are round.
    wide = w / h

    sky = np.zeros((h, w, 3), np.float32) + np.array([9, 12, 30], np.float32)

    def glow(cx, cy, rx, ry, colour, strength):
        d = ((u - cx * wide) / rx) ** 2 + ((v - cy) / ry) ** 2
        sky[:] += (np.exp(-d) * strength)[..., None] * np.array(colour, np.float32)

    glow(0.02, 0.10, 0.75, 0.60, (28, 120, 170), 0.95)
    glow(0.30, 0.95, 0.70, 0.50, (112, 52, 190), 0.95)
    glow(0.62, 0.35, 0.60, 0.45, (30, 90, 190), 0.70)
    glow(1.00, 0.92, 0.70, 0.55, (255, 104, 70), 0.85)
    glow(0.97, 0.05, 0.50, 0.45, (190, 60, 150), 0.65)
    glow(0.05, 0.75, 0.40, 0.35, (20, 170, 170), 0.50)

    sky *= 0.52  # Dark enough for a dark desktop.

    # Stars, mostly faint.
    for _ in range(900):
        sx, sy = rng.integers(2, w - 2), rng.integers(2, h - 2)
        sky[sy : sy + 2, sx : sx + 2] += 30 + 190 * rng.random() ** 5

    # The planet, lit from the upper left, and its ring.
    cx, cy, r = 0.80 * wide, 0.30, 0.235
    tilt = -0.36
    dx, dy = u - cx, v - cy
    a = dx * np.cos(tilt) + dy * np.sin(tilt)
    b = -dx * np.sin(tilt) + dy * np.cos(tilt)
    ring_r = np.sqrt(a**2 + (b / 0.27) ** 2) / r
    bands = 0.62 + 0.25 * np.sin(ring_r * 46) + 0.13 * np.sin(ring_r * 131 + 1)
    edge = lambda lo, hi: np.clip((ring_r - lo) * 60, 0, 1) * np.clip((hi - ring_r) * 60, 0, 1)
    ring = (edge(1.42, 2.08) + 0.7 * edge(2.22, 2.7)) * bands

    dist = np.sqrt(dx**2 + dy**2) / r
    disc = np.clip((1 - dist) * r * h, 0, 1)[..., None]
    nz = np.sqrt(np.clip(1 - dist**2, 0, 1))
    light = np.clip(-0.62 * dx / r - 0.52 * dy / r + 0.59 * nz, 0, 1)[..., None] ** 0.9
    body = np.array([10, 16, 48], np.float32) + light * np.array([120, 215, 235], np.float32)
    sky += (np.exp(-np.clip(dist - 1, 0, None) * 5) * 46)[..., None] * np.array([0.4, 0.9, 1.0], np.float32)

    colour = np.array([160, 226, 240], np.float32)
    behind = (ring * (b < 0) * 0.6)[..., None]
    front = (ring * (b >= 0) * 0.6)[..., None]
    sky = sky * (1 - behind) + colour * behind
    sky = sky * (1 - disc) + body * disc
    sky = sky * (1 - front) + colour * front

    # A touch of noise stops the gradients banding.
    sky += rng.normal(0, 1.6, (h, w, 1)).astype(np.float32)
    picture = Image.fromarray(np.clip(sky, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
    picture.save(options.target)


if __name__ == "__main__":
    main()
