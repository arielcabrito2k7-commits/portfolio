# Ariel Cabrito — portfolio site

Live: https://arielcabrito2k7-commits.github.io/portfolio/ (GitHub Pages, `main` branch, repo root).
Owner: Ariel Cabrito, video editor & motion graphics designer. He manages this site by asking Claude.
Pushing to `main` publishes the site within ~1–2 minutes. Commit and push every change.

## Layout
- `index.html` — the home page (work-led portfolio). **Generated** — never edit it by hand.
  Edit `src/index.tpl.html` (and `src/work.py` for the video wall), then run `python3 src/render.py`.
- `src/index.tpl.html` — page source. Placeholders `{{CARDS}} {{LIGHTBOX}} {{WKCSS}} {{WKJS}}` are filled by `src/render.py`.
- `src/work.py` — the video wall component (`VIDEOS` list, card markup, lightbox, CSS, JS).
- `media/` — every video (540×960 H.264, ~1 MB per 10 s) with a `<name>-poster.webp`, plus `showreel.mp4`.
- `projector/`, `timeline/`, `scene/` — three alternate styles (hand-maintained, `noindex`).
- `ariel-headshot.webp` — hero/about photo (cut-out of his own headshot). `ariel.webp` — older red-cap photo used by the alternate styles.
- `og-image.jpg` (1200×630 share image), `favicon.png`, `sitemap.xml`, `<key>.txt` (IndexNow key).
- `.claude/skills/advanced-website/` — the full build pipeline and scripts (`make_short.py`, `build_showreel.sh`,
  `encode_media.sh`, `extract_pdf_photo.py`, `check_site.js`, …). `.claude/skills/website-creator-advance/` — design workflow.

## Rules — keep these on every change
- **Photo:** never recolour Ariel's photo. Red light is added only by CSS around it (`.hero-glow`, `.hero-rim`).
- **Privacy:** show email and city only. No phone number, no street address.
- **Concept ads:** `media/sample-*.mp4` are spec concepts for real brands (Altenew, ZENVIA). Always label them
  "concept / not commissioned or official" — never present them as client work.
- **No invented facts:** no fake reviews, clients, logos, prices or numbers. Do not mention "18 years at Virtual Wonders".
  Tools listed are only what he uses (Premiere Pro, After Effects, Photoshop, Canva, Figma, AI video tools) — ask before adding CapCut/DaVinci.
- **Security:** every page has a Content-Security-Policy meta tag. New outside scripts must come from cdnjs / jsDelivr / unpkg,
  pinned to an exact version, with an `integrity="sha384-…"` hash and `crossorigin="anonymous"`.
  The contact form posts to Web3Forms `https://api.web3forms.com/submit` with the public access key in `FORM_KEY` (allowed in `connect-src`); keep the `_honey` spam field.
  Outside links use `target="_blank" rel="noopener noreferrer"`.
  Every page has the anti-clickjacking `<script>` right after the referrer meta (GitHub Pages can't send X-Frame-Options).
  Never write visitor input or data attributes with `innerHTML`; use `textContent`.
- **Search:** keep the title, description, canonical, Open Graph, Twitter and JSON-LD tags in `src/index.tpl.html`.
  Alternate styles stay `noindex`. Update `sitemap.xml` `<lastmod>` when content changes.
  After a deploy, ping IndexNow: POST https://api.indexnow.org/indexnow with host, the key in `<key>.txt`, keyLocation and the URL.
- **Media from Google Drive:** the Drive connector refuses files over 10 MB; files shared "anyone with the link" can be fetched from
  `https://drive.usercontent.google.com/download?id=<ID>&export=download&confirm=t`. Encode with the skill's `encode_media.sh`.

## Before pushing
1. `python3 src/render.py`
2. Serve locally (`python3 -m http.server 8773`) and run
   `node .claude/skills/advanced-website/scripts/check_site.js http://127.0.0.1:8773 / /projector/ /timeline/ /scene/`
   — no overflow, no broken images, no errors, lightbox opens. Look at a desktop (1440) and phone (390) screenshot.
3. Commit, push `main`, confirm the live URL updates.
