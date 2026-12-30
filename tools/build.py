#!/usr/bin/env python3
"""Builds the site's pages from src/. Run it from anywhere after changing src/, and commit both.

Each file in src/ starts with `title:`, `description:` and `path:` lines, then a blank line, then the
page's content. {{name}} is replaced with the part of that name below."""
import html
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://kosmicapps.com"

LAYOUT = """<!DOCTYPE html>
<html lang="en" data-mode="dark" data-accent="aqua">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{description}">
  {canonical}<meta property="og:type" content="website">
  <meta property="og:site_name" content="KosmicApps">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{description}">
  <meta property="og:image" content="{site}/assets/img/og.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="KosmicApps: apps that feel at home on COSMIC">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="/assets/img/logo.svg" type="image/svg+xml">
  <link rel="icon" href="/assets/img/favicon-32.png" type="image/png" sizes="32x32">
  <link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
  <link rel="preload" href="/assets/fonts/SchibstedGrotesk-latin.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="/assets/css/site.css">
  <script src="/assets/js/theme.js"></script>
  <script src="/assets/js/site.js" defer></script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="panel">
  <div class="wrap panel-in">
    <a class="brand" href="/"><img src="/assets/img/logo.svg" alt="" width="30" height="30">KosmicApps</a>
    <nav aria-label="Main">
      <a href="/mail/"{mail}>Mail</a>
      <a href="/workspace/"{workspace}>Workspace</a>
      <a href="/#how">How we build</a>
      <a href="https://github.com/KosmicApps">GitHub</a>
    </nav>
    <span class="clock" aria-hidden="true"></span>
    <a class="get" href="/#install">Install</a>
  </div>
</header>
<main id="main">
{content}
</main>
<footer>
  <div class="wrap foot">
    <div>
      <p>KosmicApps makes free software for the COSMIC™ desktop. COSMIC is a trademark of System76. KosmicApps is independent, and isn't affiliated with or endorsed by System76.</p>
      <p>Slack, Gmail, Google Calendar, Google Meet, WhatsApp, Jira and Outlook are trademarks of their owners.</p>
    </div>
    <div><b>Apps</b><ul><li><a href="/mail/">KosmicMail</a></li><li><a href="/workspace/">KosmicWorkspace</a></li><li><a href="/#install">Install</a></li></ul></div>
    <div><b>Source</b><ul><li><a href="https://github.com/KosmicApps/KosmicMail">KosmicMail</a></li><li><a href="https://github.com/KosmicApps/KosmicWorkspace">KosmicWorkspace</a></li><li><a href="https://github.com/KosmicApps/packages">Packages</a></li></ul></div>
    <div><b>Help</b><ul><li><a href="mailto:hello@kosmicapps.com">Email us</a></li><li><a href="/privacy/">Privacy policy</a></li></ul></div>
  </div>
</footer>
</body>
</html>
"""


def picture(folder, name, alt, sizes, eager=False, cls=""):
    small, width, height = (1200, 2337, 1485) if folder == "mail" else (1050, 2100, 1350)
    base = f"/assets/img/{folder}/{name}"
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    klass = f' class="{cls}"' if cls else ""
    return (f'<img{klass} src="{base}.webp" srcset="{base}-{small}.webp {small}w, {base}.webp {width}w" sizes="{sizes}" '
            f'width="{width}" height="{height}" alt="{html.escape(alt)}" {load}>')


# {{shot folder/name | alt text | sizes | eager}}
def shot(match):
    parts = [p.strip() for p in match[1].split("|")]
    folder, name = parts[0].split("/")
    return picture(folder, name, parts[1], parts[2], eager="eager" in parts[3:])


# The mail tour: heading, text, picture, alt text, and the highlight's left, top, width and height
# as percentages of the picture.
TOUR = [
    ("Add an account in a minute", "Sign in to Gmail or Outlook in your browser, so your password never goes into the app. Or add any IMAP and SMTP server by hand.", "add-account", "The accounts panel, with buttons to sign in with Google or Microsoft, or to add another server", "69.45,4.85,29.95,94.14"),
    ("Every account in one sidebar", "Home and work sit side by side, each with its own folders and unread counts. Collapse the sidebar when you want the room.", "inbox-newsletter", "Two accounts in the sidebar, an inbox, and a newsletter open in the reader", "0.60,4.85,15.96,91.72"),
    ("Conversations stay together", "Replies are grouped in the message list. Open a conversation to see every message in order, and close it when you're done.", "thread", "A two-message conversation opened in the message list", "18.31,10.64,29.31,20.94"),
    ("HTML mail, even in the dark", "Newsletters and receipts are drawn by a real browser engine, then adapted to your dark theme. Remote images stay blocked unless you allow them.", "weather", "A weather newsletter shown in the reader in dark mode", "50.15,25.19,49.25,35.02"),
    ("Attachments up front", "Files are listed above the message with their names and sizes, so nothing hides at the bottom.", "attachments", "A message with three pictures attached, listed above the text", "50.32,23.84,37.66,6.40"),
    ("Star what you'll need again", "Tickets, bookings, the thing to reply to later. Starred gathers them from every folder of the account.", "starred", "A starred train ticket email with its PDF attached", "18.31,21.01,29.31,8.42"),
    ("Reply without losing your place", "The composer opens over your mail and quotes what you're answering. Save it and finish later if you like.", "composer", "The composer open over the inbox, replying to a message", "25.07,15.76,49.85,68.55"),
    ("Tidy up in one go", "Select a handful of messages, or all of them, and archive, star or delete them together. Changes show at once, and are undone if the server says no.", "bulk-select", "Five messages selected, with buttons to archive, delete or star them", "64.87,39.19,19.68,23.57"),
]


def tour():
    steps = "\n".join(
        f'      <article class="step" data-mark="{mark}"><h3>{title}</h3><p>{text}</p>'
        f'{picture("mail", name, alt, "100vw")}</article>'
        for title, text, name, alt, mark in TOUR)
    frames = "\n".join("        " + picture("mail", name, "", "(max-width: 900px) 1px, 64vw") for _, _, name, _, _ in TOUR)
    return f"""<div class="tour-in">
    <div>
{steps}
    </div>
    <div class="viewer" aria-hidden="true"><div class="frame">
{frames}
        <div class="mark"></div>
    </div></div>
  </div>"""


def build(source):
    head, _, content = source.read_text().partition("\n\n")
    meta = dict(line.split(": ", 1) for line in head.splitlines())
    content = content.replace("{{tour}}", tour())
    content = re.sub(r"\{\{shot (.+?)\}\}", shot, content)
    assert "{{" not in content, source
    path = meta["path"]
    current = lambda p: ' aria-current="page"' if path == p else ""
    page = LAYOUT.format(title=html.escape(meta["title"]), description=html.escape(meta["description"]), site=SITE,
                         canonical="" if path.endswith(".html") else f'<link rel="canonical" href="{SITE}{path}">\n  <meta property="og:url" content="{SITE}{path}">\n  ',
                         mail=current("/mail/"), workspace=current("/workspace/"), content=content.strip())
    out = ROOT / path.strip("/")
    if not path.endswith(".html"):
        out = out / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page)
    return path


paths = [build(p) for p in sorted((ROOT / "src").glob("*.html"))]
urls = "".join(f"  <url><loc>{SITE}{p}</loc></url>\n" for p in paths if not p.endswith(".html"))
(ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')
(ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
print("Built", ", ".join(paths))
