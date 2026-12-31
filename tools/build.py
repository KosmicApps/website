#!/usr/bin/env python3
"""Builds the site's pages from src/. Run it from anywhere after changing src/, and commit both.

Each file in src/ starts with `title:`, `description:` and `path:` lines, then a blank line, then the
page's content. {{name}} is replaced with the part of that name below. `crumb:` is the page's short name
for search engines, and `robots:` sets what they may do with it."""
import datetime
import html
import json
import pathlib
import re
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://kosmicapps.com"

LAYOUT = """<!DOCTYPE html>
<html lang="en" data-mode="dark" data-accent="sky">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{description}">
  {canonical}{robots}<meta property="og:type" content="website">
  <meta property="og:site_name" content="KosmicApps">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{description}">
  <meta property="og:image" content="{site}/assets/img/og.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="KosmicApps: made for COSMIC, only COSMIC">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="/assets/img/logo.svg" type="image/svg+xml">
  <link rel="icon" href="/assets/img/favicon-32.png" type="image/png" sizes="32x32">
  <link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
  <link rel="preload" href="/assets/fonts/SchibstedGrotesk-latin.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="/assets/css/site.css">
  <script src="/assets/js/theme.js"></script>
  <script src="/assets/js/site.js" defer></script>
  {data}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="panel">
  <div class="wrap panel-in">
    <a class="brand" href="/"><img src="/assets/img/logo.svg" alt="" width="30" height="30">KosmicApps</a>
    <nav aria-label="Main">
      <a href="/mail/"{mail}>Mail</a>
      <a href="/workspace/"{workspace}>Workspace</a>
      <a href="/#native">Why native</a>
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
      <p>The names of other services are trademarks of their owners.</p>
    </div>
    <div><b>Apps</b><ul><li><a href="/mail/">KosmicMail</a></li><li><a href="/workspace/">KosmicWorkspace</a></li><li><a href="/#install">Install</a></li></ul></div>
    <div><b>Compare</b><ul><li><a href="/cosmic-email-client/">Email clients for COSMIC</a></li><li><a href="/ferdium-alternative/">Ferdium alternative</a></li><li><a href="/workspace-app-alternatives/">Rambox and Franz alternatives</a></li></ul></div>
    <div><b>Source</b><ul><li><a href="https://github.com/KosmicApps/KosmicMail">KosmicMail</a></li><li><a href="https://github.com/KosmicApps/KosmicWorkspace">KosmicWorkspace</a></li><li><a href="https://github.com/KosmicApps/packages">Packages</a></li></ul></div>
    <div><b>Help</b><ul><li><a href="mailto:hello@kosmicapps.com">Email us</a></li><li><a href="/privacy/">Privacy policy</a></li></ul></div>
  </div>
</footer>
</body>
</html>
"""


def picture(path, alt, sizes, eager=False):
    small, width, height = (1200, 2400, 1549) if path == "desktop" else (1100, 2200, 1492)
    base = f"/assets/img/{path}"
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<img src="{base}-{width}.webp" srcset="{base}-{small}.webp {small}w, {base}-{width}.webp {width}w" sizes="{sizes}" '
            f'width="{width}" height="{height}" alt="{html.escape(alt)}" {load}>')


# {{shot folder/name | alt text | sizes | eager}}
def shot(match):
    parts = [p.strip() for p in match[1].split("|")]
    return picture(parts[0], parts[1], parts[2], eager="eager" in parts[3:])


# The mail tour: heading, text, picture, alt text, and the highlight's left, top, width and height
# as percentages of the picture.
TOUR = [
    ("Set up before the kettle boils", "Sign in to Gmail or Outlook in your browser, so your password never goes near the app. iCloud, Fastmail or your own server? Any IMAP account works.", "add-account", "The accounts panel, with buttons to sign in with Google or Microsoft, or to add another server", "63.6,14.5,31.0,77.4"),
    ("Every account, one sidebar", "Home and work sit side by side, each with its own folders and unread counts. No more switching, no more wondering which inbox it went to.", "newsletter", "Two accounts in the sidebar, an inbox, and a newsletter open in the reader", "5.4,13.0,14.2,71.7"),
    ("Conversations that stay together", "The whole story reads in order, with your own replies in their place. Earlier messages fold down to a line each, and a click opens them again.", "thread", "A three-message conversation in the reader, with the newest message open and the earlier two folded", "46.0,14.3,47.1,50.3"),
    ("Beautiful after dark", "Tickets, receipts and newsletters are drawn by Servo, a real browser engine written in Rust, then adapted to your dark theme. Your eyes will thank you at midnight.", "ticket", "A train ticket email shown in the reader in dark mode", "50.5,32.7,37.5,38.7"),
    ("Attachments up front", "Files sit above the message with their names and sizes, so nothing hides at the bottom.", "attachments", "A message with three pictures attached, listed above the text", "49.5,25.9,39.4,5.0"),
    ("Star it, find it, done", "Tickets, bookings, the thing to reply to later. Starred gathers them from every folder of the account.", "starred", "A starred train ticket email with its PDF attached", "20.0,14.7,24.5,9.3"),
    ("Reply without losing your place", "The composer has a window of its own, so your mail stays open beside it. Send from any of your addresses, or close it and finish the draft later.", "composer", "The composer in its own window, replying to a message", "44.1,20.3,50.1,58.5"),
    ("Sorted before you've seen it", "Rules file new mail while KosmicMail is running, even with its window closed. Match the sender, subject, text or attachments, then move it, star it, mark it as read or bin it.", "rules", "The rules panel, with rules for train tickets, receipts and prize draws", "63.6,14.5,31.0,77.4"),
    ("Inbox zero, in one go", "Pick a handful of messages, or all of them, and archive, star or delete them together. Changes show at once, and if you move the wrong thing, you have six seconds to undo it.", "bulk-select", "Four messages selected, with buttons to archive, delete or star them", "58.1,39.8,22.9,19.5"),
]


def tour():
    steps = "\n".join(
        f'      <article class="step" data-mark="{mark}"><h3>{title}</h3><p>{text}</p>'
        f'{picture(f"mail/{name}", alt, "100vw")}</article>'
        for title, text, name, alt, mark in TOUR)
    frames = "\n".join("        " + picture(f"mail/{name}", "", "(max-width: 900px) 1px, 64vw") for _, _, name, _, _ in TOUR)
    return f"""<div class="tour-in">
    <div>
{steps}
    </div>
    <div class="viewer" aria-hidden="true"><div class="frame">
{frames}
        <div class="mark"></div>
    </div></div>
  </div>"""


# What search engines are told about each app and page (schema.org).
ORG = {"@type": "Organization", "@id": f"{SITE}/#org", "name": "KosmicApps", "url": f"{SITE}/",
       "logo": f"{SITE}/assets/img/apple-touch-icon.png", "email": "hello@kosmicapps.com", "sameAs": ["https://github.com/KosmicApps"]}


def app(name, path, category, about, shot):
    repo = f"https://github.com/KosmicApps/{name}"
    return {"@type": "SoftwareApplication", "@id": f"{SITE}{path}#app", "name": name, "url": f"{SITE}{path}", "description": about,
            "applicationCategory": category, "operatingSystem": "Linux", "image": f"{SITE}/assets/img/{shot}-2200.webp",
            "screenshot": f"{SITE}/assets/img/{shot}-2200.webp", "downloadUrl": f"{repo}/releases/latest", "sameAs": [repo],
            "license": "https://www.gnu.org/licenses/gpl-3.0.html", "isAccessibleForFree": True,
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "publisher": {"@id": f"{SITE}/#org"}}


MAIL = app("KosmicMail", "/mail/", "CommunicationApplication", "A native email client for the COSMIC desktop on Linux, for Gmail, Outlook and any IMAP account.", "mail/ticket")
WORKSPACE = app("KosmicWorkspace", "/workspace/", "BusinessApplication", "A native app for the COSMIC desktop on Linux that keeps Slack, Teams, Gmail and any other website in one window.", "workspace/chat")
APPS = {"/": [MAIL, WORKSPACE], "/mail/": [MAIL], "/workspace/": [WORKSPACE]}


def structured(meta):
    path = meta["path"]
    if "robots" in meta:
        return ""
    graph = [ORG, {"@type": "WebSite", "@id": f"{SITE}/#site", "name": "KosmicApps", "url": f"{SITE}/", "publisher": {"@id": f"{SITE}/#org"}}]
    graph += APPS.get(path, [])
    if path != "/":
        names = [("KosmicApps", "/"), (meta.get("crumb") or meta["title"].split(":")[0].split(" · ")[0], path)]
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": name, "item": SITE + p} for i, (name, p) in enumerate(names, 1)]})
    text = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("<", "\\u003c")
    return f'<script type="application/ld+json">{text}</script>'


def changed(source):
    """The day a page's text last changed: today if it has uncommitted changes, or else its last commit."""
    git = lambda *args: subprocess.run(["git", *args, "--", source], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    return datetime.date.today().isoformat() if git("status", "--porcelain") else git("log", "-1", "--format=%cs")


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
                         robots=f'<meta name="robots" content="{meta["robots"]}">\n  ' if "robots" in meta else "", data=structured(meta),
                         mail=current("/mail/"), workspace=current("/workspace/"), content=content.strip())
    out = ROOT / path.strip("/")
    if not path.endswith(".html"):
        out = out / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page)
    return path, changed(source)


pages = [build(p) for p in sorted((ROOT / "src").glob("*.html"))]
urls = "".join(f"  <url><loc>{SITE}{p}</loc><lastmod>{day}</lastmod></url>\n" for p, day in pages if not p.endswith(".html"))
(ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')
(ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
print("Built", ", ".join(p for p, _ in pages))
