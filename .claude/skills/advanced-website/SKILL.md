---
name: advanced-website
description: Build a creator/editor/designer portfolio website that is filled with the person's REAL work — their photo pulled from a resume PDF, videos and images pulled from their Google Drive, a 16:9 showreel cut automatically from their clips, a video wall with a play-with-sound lightbox — in up to three distinct art directions (Projector, Timeline, Scene), red/black or any palette, checked in a browser, published as Claude artifacts and assembled for GitHub Pages. Use when someone asks for a portfolio or personal site "with my work", "use my videos/Drive", "make a showreel", "more versions", "make it live", or says "advanced-website".
---

# Advanced Website

The complete pipeline from a real build (a video editor's portfolio). It extends
`website-creator-advance` (design workflow, art direction, fix list) — read that skill too.
`<skill>` = this folder.

## What is in here
- `templates/v1-projector/` — main version: generative p5 hero (`art.js`, seed in `HERO_ART`),
  big cut-out portrait whose top aligns with the h1 (JS `sizePhoto()`), showreel frame with two
  side clips, 12-video wall, AI-series feature, work list with real thumbnails, Three.js morph
  services section with an image per chapter, about stats, experience, contact with Copy email.
  `art-lab.html` tunes the hero art; `philosophy.md` is its algorithmic philosophy.
- `templates/v2-timeline/` — the site as an editing app: viewer with the portrait, fixed bottom
  scroll timeline (sections as clips, playhead = scroll), work as clips on V1/V2/A1 tracks with
  thumbnail backgrounds, effect-control panels with images, skill levels as LED audio meters,
  career as an EDL table, red contact block.
- `templates/v3-scene/` — the site as a film: letterbox bars open on load, film grain, title card,
  subtitle line, screenplay sluglines ("Sc. 1 — INT. SCREENING ROOM — NIGHT"), dialogue-format
  about, shot cards for services, filmography, end credits ("Fin.") as contact.
- `templates/work.py` — the shared video wall: `VIDEOS` list, `cards()`, `LIGHTBOX`, `CSS`, `JS`
  (muted previews play only while in view; click opens a dialog that plays with sound; Esc closes;
  stops Lenis via `window.__lenis`). Inject with Python string replace, never by hand.
- `scripts/` — `extract_pdf_photo.py`, `encode_media.sh`, `build_showreel.sh`,
  `assemble_site.sh`, `check_site.js`, `shoot.js`, `build-artifact.py` (usage in each header).

All templates contain the previous client's content; replace every name, fact, link and media
file. Keep the structure.

## 1. Collect the person's material
- **Resume / PDFs** (uploads): read them for name, role, summary, experience, education, skills
  (levels → V2 meters), languages, email. Get the portrait and the real portfolio link with
  `python3 -I <skill>/scripts/extract_pdf_photo.py file.pdf outdir` — it combines soft masks so a
  cut-out keeps transparency, and prints link URIs (printed text is often uppercased and broken;
  Drive IDs are case-sensitive).
- **Privacy:** on a public page show email and city only; leave phone and street address off
  unless the user asks. Never recolour their photo (no duotone/red glow) unless asked.
- **Google Drive** (connector): `search_files` with `'<folderId>' in ancestors` (pages of ~100; huge
  results land in a tool-results file — parse with jq), and `mimeType = 'video/mp4' and owner =
  'me'` for every video. Filter out `.mts` code files. `download_file_content` saves binaries to
  tool-results files; **the connector refuses files over 10 MB** — pick smaller clips (scene
  exports) and list the big ones (full episodes, long ads) for the user to upload directly.
- Make a contact sheet (ffmpeg frames → PIL grid) and LOOK at every clip before choosing.

## 2. Encode media
`bash <skill>/scripts/encode_media.sh <media_dir> name=src.mp4@posterSec ...` → 540×960 H.264
(~0.7–1.4 MB per 10 s) + WebP poster. Images: PIL → WebP ≤900 px. Keep total media ≲ 20 MB.

## 3. Showreel
Write a plan (format in the script header) and run
`bash <skill>/scripts/build_showreel.sh plan.txt <src_dir> <media_dir>/showreel.mp4`.
Proven structure (~45 s, 1.8–2.4 s per shot): title card → **ads & commercial first** (clients
hire for ads) → chapter cards per series → three-across "tri" shots for vertical footage,
single shots over their own blurred fill, a "wide" shot for 16:9 sources → red end card with the
email. Silent by default (offer to lay a music track). Check frames from the finished reel; don't
copy text from a client's poster that looks misspelled — ask instead.

## 4. Build the versions
Copy the templates, then edit with Python replacements (assert each match count). Update
`templates/work.py` `VIDEOS` for the new clips and regenerate the grid in each version by
replacing the block between `<div class="wk-grid">` and `<div class="wk-ai">`. Palette: tokens on
`:root` only; red/black = `--accent:#e1131b; --on-accent:#fff`, hero art `core:'#e1131b'`.

## 5. Bugs already hit — avoid them
- Image `height` attributes win over CSS `aspect-ratio`: always add `height:auto`.
- Duplicate counters inside cards overlapped titles — keep card meta to title/subtitle/kind.
- A centred huge title over a centred portrait covers the face: put the portrait to one side on
  desktop; on phones fade it and add text-shadow.
- `.hero-foot` with `space-between` pushed buttons onto the portrait: stack them under the lead.
- ffmpeg inside a `while read` loop eats the plan file: always `-nostdin`.
- drawtext with apostrophes: use `textfile=`, never inline quotes.
- A red subtitle on a red card vanishes: the script switches it to dark automatically.
- Python `http.server` drops video range requests in Playwright (`reqfail` on mp4) — harmless.
- Everything from `website-creator-advance` §5 still applies (comment nesting, `.hero .wrap`,
  GSAP `y` vs `yPercent`, p5 `redraw()` in setup).

## 6. Verify
Serve each version (`python3 -m http.server`), then `node <skill>/scripts/shoot.js <url> <dir>/`
(edit its section id list) and read the screenshots at 1440 and 390, and
`node <skill>/scripts/check_site.js <base> / /timeline/ /scene/` — overflow must be 0, no broken
images, no errors, lightbox opens.

## 7. Publish
- **Claude artifacts:** Artifact `quickstart` first; `build-artifact.py <dir> <dir>/dist` strips the
  document wrapper; copy `media/` and the portrait into `dist`; publish with a `files` map of every
  asset (later updates may send only the changed files). Pages are private until shared.
- **GitHub Pages (a real address):** `bash <skill>/scripts/assemble_site.sh site v1 media
  timeline=v2 scene=v3` puts V1 at `/` and the others in subfolders sharing `../media`, adds
  `.nojekyll`; add footer links between versions; `git init`, commit with the user's GitHub
  noreply email. Cloud sessions cannot create repos: the user creates an empty public repo and
  grants Claude access (claude.ai/connect-github), then attach it with `add_repo` (push), push
  `main`, and enable Pages (`gh api repos/<o>/<r>/pages -X POST -f source[branch]=main -f
  source[path]=/`). Tell the user the repo and media become public.

## 8. Report
Links to every version, which real files were used, what was too big to fetch, what is still a
placeholder (e.g. weddings/events with no samples), privacy choices, and that cloud files are lost
when the session ends unless pushed.
