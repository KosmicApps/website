# Working on kosmicapps.com

The website for KosmicApps, which makes KosmicMail and KosmicWorkspace for the COSMIC desktop. Several
people and Claude sessions update it, so read this and the top of `HISTORY.md` before you start.

**Everything here is public.** The repo is open, and GitHub Pages serves every file in it, this one
included. Keep out private details, unreleased plans and anything about accounts or reviews.

## Making a change
1. `git pull` first. Someone else may have changed the site since your copy.
2. Edit `src/`, never the built `.html` files: the next build replaces them. The shared header, footer,
   page data for search engines and the mail tour are in `tools/build.py`.
3. Run `python3 tools/build.py`. It also writes `sitemap.xml` and `robots.txt`.
4. Look at the page: `python3 -m http.server 8000`. Check it wide and narrow, in light and dark.
5. Add an entry to `HISTORY.md`.
6. Commit the sources, the built pages and `HISTORY.md` together.

**Pushing to `main` publishes the site**, usually within a few minutes. Push only when the owner has asked for the
change to go live, then check the live page. If you're unsure, stop at the commit and ask.

## Words
- British English, short and plain, with some warmth and wit. Read the page you're changing first and match it.
- No em dashes.
- Say only what's true today and has been checked. Describe a feature once its release is out, not before.
- Numbers need a measurement, and a note of how it was made. Comparisons with other apps need checking
  against their own source or pricing page, with the date. Be fair to them.
- KosmicApps is independent of System76. Keep the trademark note in the footer.
- Ask the owner before changing the privacy policy or what the site says about Gmail access. When the
  policy changes, change its date too.

## Pages and pictures
- Plain HTML, CSS and JavaScript. No frameworks, trackers or cookies, and nothing loaded from other sites:
  the privacy policy promises that.
- A new page needs `title:`, `description:` and `path:` at the top, and a link from somewhere.
- Don't rename or remove a page's address: people and search engines link to it.
- Screenshots are of the real apps with invented people, taken as `tools/screenshots/README.md` says.
  Never use real mail, messages or accounts. Every picture needs alt text.

## When an app has a release
- Install links go to each app's latest release, so they don't need changing.
- Update the app's page if users will notice what's new, and "Moving fast" on KosmicWorkspace's page.
- Check whether the screenshots, comparison pages and descriptions in `tools/build.py` are still right.

## HISTORY.md
Newest first. One short entry for each change that goes live: the date, what changed for visitors, and
why if it isn't obvious. Note anything left to do, so the next session can pick it up. Git has the details.
