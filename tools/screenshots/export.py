"""Turns raw captures of the nested desktop into the site's pictures.

Every picture is cut to the same frame: the window, with the same strip of wallpaper all round.
The home page's picture shows both apps on one desktop.

    python3 -I export.py RAW_FOLDER ../../assets/img

Pictures with no raw capture in the folder are left as they are.
"""
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

# The window in the 3840x2400 capture: 1400x900 at 200%, plus its 2 px focus border.
WINDOW = (516, 296, 3324, 2104)
MARGIN = 150
HERO = (400, 180, 3840, 2400)
NAMES = {
    "mail-newsletter": "mail/newsletter", "mail-ticket": "mail/ticket", "mail-thread": "mail/thread",
    "mail-weather": "mail/weather", "mail-attachments": "mail/attachments", "mail-starred": "mail/starred",
    "mail-composer": "mail/composer", "mail-bulk": "mail/bulk-select", "mail-accounts": "mail/add-account",
    "mail-rules": "mail/rules",
    "ws-chat": "workspace/chat", "ws-calendar": "workspace/calendar", "ws-board": "workspace/board",
    "ws-call": "workspace/call", "ws-services": "workspace/services", "ws-home": "workspace/home",
}


def save(image, target, widths):
    for width in widths:
        small = image.resize((width, round(image.height * width / image.width)), Image.LANCZOS)
        small.save(f"{target}-{width}.webp", quality=84, method=6)


def export(raw, out, name):
    image = Image.open(raw / f"{name}.png").convert("RGB")
    if name == "duo":
        return save(image.crop(HERO), out / "desktop", (1200, 2400))
    left, top, right, bottom = WINDOW
    save(image.crop((left - MARGIN, top - MARGIN, right + MARGIN, bottom + MARGIN)), out / NAMES[name], (1100, 2200))


if __name__ == "__main__":
    raw, out = map(pathlib.Path, sys.argv[1:3])
    names = [name for name in [*NAMES, "duo"] if (raw / f"{name}.png").exists()]
    with ProcessPoolExecutor(6) as pool:
        list(pool.map(export, [raw] * len(names), [out] * len(names), names))
    print("Exported", ", ".join(names))
