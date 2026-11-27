---
name: website-creator-advance
description: Build an agency-level, cinematic website (portfolio, landing page, personal brand, creator or studio site) that does not look AI-made — seeded generative p5.js hero art, a Three.js object that morphs on scroll, GSAP + Lenis choreography, a calm pricing zone, mobile/reduced-motion fixes, browser-verified, then published as an Artifact. Ships a working dark-cinematic portfolio template to start from. Use when the user asks for a portfolio, "agency-level", "award-style", "cinematic", "abstract", "premium" or "not AI-looking" website, or says "website-creator-advance".
---

# Website Creator Advance

The stack from the "3 Claude skills" video, battle-tested on a real build. Layers:
direction (taste-skill rules) → signature visual (algorithmic-art) → wow moment
(Meng To's Three.js/GSAP skills) → fix list → verify → publish → brand skill.

`<skill>` = this folder. `template/` is a finished, verified site:
- `index.html` — dark cinematic portfolio (video creator). Sections: hero with live
  generative canvas + timecode HUD, showreel frame + modal, work list with cursor-follow
  preview, pinned 3D "craft" section (3 chapters, morph targets), stats, rates (static),
  contact, footer. Every placeholder marked `EDIT`.
- `art.js` — "Projector Drift" p5 sketch (instance mode): `ProjectorDrift.mount(el, params)`
  (live, pointer-reactive, pauses offscreen/hidden, scales down on phones) and
  `ProjectorDrift.still(params, w, h)` → dataURL (used for posters & thumbnails).
- `art-lab.html` — Anthropic algorithmic-art viewer with sliders/seed + "Copy settings".
- `philosophy.md` — the algorithmic philosophy (write a new one per brand).

## 0. Brief
Ask (AskUserQuestion, 3 questions max): what the site is for / who, the vibe, real content
or placeholders. Write: kind, audience, one main action, sections, feeling.
No brand name? Use a clearly fictional placeholder and mark every swap point `EDIT`.

## 1. Direction
- Read `design-taste-frontend` (taste-skill) SKILL.md for its anti-slop rules: no violet,
  no centred hero + 3 cards, one system, equal edges, hover lift 2px / photo zoom 1.03,
  buttons step + press, real copy (h1 names what/for whom + one hard fact, buttons = verb + object).
- **Conflict to know:** taste-skill forbids dark pages, effects and 3D for "service/other"
  kinds (portfolios, studios). If the user wants cinematic/abstract, use taste-skill for
  type/palette/copy only and do NOT run its gate (it will fail by design). Say so in the report.
- Pick type from `taste-skill/library/type.json`. Used here: Archivo (wdth 62–72, 800,
  uppercase) for display, Instrument Serif italic for one accent word, JetBrains Mono for
  labels/timecodes. Palette as tokens on `:root`; neutrals tinted toward the accent.

## 2. Signature visual (algorithmic-art)
- Write `philosophy.md` for the brand (4–6 paragraphs), then adapt `art.js`: keep the
  mount/still API, change the algorithm. Keep seed + params in one object (`HERO_ART`).
- Build the lab from `algorithmic-art/templates/viewer.html` (keep its sidebar/seed/actions)
  loading the same `art.js`. Let the user pick a seed.
- Reuse the sketch for posters, project thumbnails and the contact background via `still()`
  with different seeds/colours — cohesive placeholders until real media arrives.

## 3. Wow moment (Meng To skills)
Read as needed: `build-awwwards-quality-sites`, `webgl-3d-object`, `threejs`, `gsap`,
`cinematic-gsap-lenis-motion-system`, `masked-reveal`. Template pattern:
- One `SphereGeometry` → `mergeVertices` (no seam) → 3 morph targets built by functions
  (the cut / the twist / the lens), normals via `computeVertexNormals`, morphAttributes for
  position + normal. `MeshPhysicalMaterial` metalness 1, roughness ~0.14, clearcoat,
  `RoomEnvironment` PMREM, `envMapIntensity ~2.2`, two weak coloured point lights.
- Section `height:340vh` + inner `position:sticky; height:100svh` (no GSAP pin needed);
  `ScrollTrigger` scrub progress → morph weights (smoothstep) + chapter class + tick bars.
- Chapters stacked with `display:grid` + `grid-area:1/1` (never absolute — overlaps).
- Lenis is the ONE smooth-scroll engine: `lenis.on('scroll', ScrollTrigger.update)`,
  `gsap.ticker.add(t => lenis.raf(t*1000))`, `lagSmoothing(0)`; off under reduced motion.
- 3D in one section only. Never on pricing, forms or legal.

## 4. Fix list (always)
1. Phones: ~40% line count, 60% segments, DPR cap 1.5 (2 desktop); pause canvases and
   WebGL with IntersectionObserver + `visibilitychange`.
2. Rates/FAQ/forms stay static.
3. `prefers-reduced-motion`: art renders one still, no Lenis, no scrub, sticky section
   becomes a normal stacked list, 3D renders one frame, all CSS animation off, nothing hidden.
4. WebGL failure / context loss → `.no-gl` CSS fallback orb.
5. Headings keep an unsplit `aria-label` when split into words.

## 5. Bugs already hit — avoid them
- Never write `<!-- ... -->` inside an HTML comment: it closes early and dumps text on the page
  (also caused 210px sideways scroll on phones).
- `.hero .wrap` also matched nested `.hud .wrap` → HUD collided with hero text. Use `.hero > .wrap`.
- GSAP reads a CSS `translateY(105%)` start as **px `y`**; animating only `yPercent` leaves
  words hidden. Always `fromTo({yPercent:105, y:0}, {yPercent:0, y:0})`.
- p5 `redraw()` inside `setup()` is ignored; capture stills at the end of the first `draw()`
  and remove the instance in a `setTimeout`.
- Amber-tinted metal under a dim env reads as chocolate: keep tints near-silver, raise env intensity.
- Playwright: launch plain `chromium.launch()` — GPU/swiftshader flags got blocked by the
  permission classifier. Start the http server as its own command.

## 6. Verify
```bash
cd <site> && nohup python3 -m http.server 8765 >/dev/null 2>&1 &
node <skill>/scripts/shoot.js http://127.0.0.1:8765/index.html ./shots/
```
Shoots hero, every section and 3 scroll points of the 3D section at 1440 and 390; prints
`overflowX` (must be 0) and console/page errors (must be none besides GL perf warnings).
Read the screenshots (combine into a contact sheet with PIL). Also check reduced motion
(`newPage({reducedMotion:'reduce'})`) and the art lab. Fix, re-shoot once.

## 7. Publish (Artifact)
- Call Artifact `quickstart` (intent other) first.
- `python3 <skill>/scripts/build-artifact.py <site> <site>/dist` strips doctype/html/head/body.
- Publish `dist/page.html` with `files: {"art.js": ..., "art-lab.html": ...}` and an `icon`.
  Title = a name ("<Name> Portfolio"), never "Name — explainer".
- Artifact limits: YouTube/iframes blocked (reel plays only on real hosting), mailto
  unreliable (show the address as text), scripts only from cdnjs/jsdelivr npm/unpkg.
- Tell the user it's private until shared, and that the cloud folder is ephemeral.

## 8. Brand skill (after real content)
With `skill-creator`, save `<brand>-brand`: tokens, fonts + scale, layout rules, the art
code + seed, motion rules, do/don't, ~12 brand checks. Test on a second page (About).
