# kosmicapps.com

The website for [KosmicApps](https://github.com/KosmicApps): apps for the COSMIC desktop.

The pages are plain HTML, CSS and JavaScript, with no trackers and nothing loaded from other sites.
GitHub Pages serves the `main` branch as it is, so built pages are committed too.

- `src/`: what each page says. Edit these, not the built `.html` files.
- `tools/build.py`: puts the shared header and footer around each page. Run it after changing `src/`.
- `assets/`: styles, scripts, the font and pictures.
- `brand/`: the KosmicApps icon, with a 1024px PNG for uploading elsewhere.
- `tools/screenshots/`: takes the screenshots, on a separate COSMIC desktop with invented mail and pages.

To look at the site locally:

```sh
python3 tools/build.py && python3 -m http.server 8000
```

Every screenshot shows the real app with invented people. Never use real mail or messages.

Changing the site? `AGENTS.md` says how, and `HISTORY.md` lists what has changed.
