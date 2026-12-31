# Screenshots

Every picture of the apps on this site is a real screenshot, of the installed apps on COSMIC's own
compositor. None of them may show anyone's real mail or messages, so the apps run on a separate,
invisible desktop, against invented mail and web pages for an invented person, Robin Ellis. Every
address uses the reserved `.example` domain or goes to a server on this machine.

- `screenshots.sh`: runs that desktop and the apps on it. Its settings, D-Bus and keyring are its
  own, so your real apps can stay open.
- `imap_server.py` and `mail.py`: a small IMAP server, and the mail in it. Dates are relative to when
  it starts, and a restart brings the original mail back.
- `pages_server.py` and `pages/`: a proxy that stands in for every website, and our own pages for it
  to show. They're not copies of the real services.
- `profiles.ron`: the KosmicWorkspace profiles in the pictures.
- `wallpaper.py`: draws the wallpaper, which is ours. Its colours are what show through the glass.
- `export.py`: cuts every shot to the same frame and saves it for the site.

## Taking the shots

1. `sudo apt install weston xwayland xdotool`, and install the apps you want to show.
2. `./screenshots.sh up`, then `./screenshots.sh mail` or `workspace`. Run one at a time, so its
   window opens in the middle.
3. The first time, add both accounts to KosmicMail as **Custom IMAP/SMTP** accounts:
   `robin@ellis.example` and `robin@northlight.example`, password `screenshots`, IMAP server
   `localhost` port 1993, SMTP server `localhost` port 1587. They're kept for next time. There is no
   SMTP server, so sending fails; the composer can still be shown.
4. Click and type with `./screenshots.sh do mousemove 1428 1217 click 1`, move the pointer away with
   `do mousemove 30 2380`, and save with `./screenshots.sh shot mail-ticket`. The names are in
   `export.py`; `duo` is the home page's picture, with both apps.
5. `python3 -I export.py work/raw ../../assets/img`. It replaces the pictures that are in `work/raw` and
   leaves the rest.
6. `./screenshots.sh down`.

If a new shot moves things in the window, update that step's highlight in `TOUR` in
`tools/build.py`: its left, top, width and height, as percentages of the exported picture.
