# Keyboard Shortcut Viewer

Pick any keyboard shortcut, on a MacBook or a Windows / Linux laptop, QWERTY or AZERTY, and export it as a clean image: the full keyboard or compact keycaps, in PNG, JPG, WebP or SVG.

Live at https://ksv.trgnn.com/.

## Run it locally

```sh
python3 tools/serve.py          # http://localhost:8124/, with the production headers
node --test 'tests/*.test.mjs'  # selection rules and SVG snapshots
```

No install, no build step: the site is plain files in `site/`.

## Deploy

Every push to `main` redeploys `site/` (a static Cloudflare Worker, `wrangler.jsonc`, built by Workers Builds). A release is a tag: `tools/tag-release.sh vX.Y "description"` bumps `KSV_VERSION`, folds it into the last commit and lays an annotated tag; it never pushes (`git push --force-with-lease --follow-tags`).

## How it is built

Static HTML/CSS/JS site: vanilla, no framework, no build step. No runtime dependency and no third-party request: fonts are self-hosted. Production headers (CSP…) live in `site/_headers`, and the dev server (`tools/serve.py`) sends the same ones. Monorepo: only `site/` is deployed, as a static Cloudflare Worker (`wrangler.jsonc`) rebuilt by Workers Builds on every push to `main`; `tools/`, `tests/` and the CI live at the repo root. Tooling stays small: Python scripts for the favicon set and the fonts, a bash script for releases, Node's built-in test runner.

```text
keyboard-shortcut-viewer/
├── site/                        — the DEPLOYED site (Cloudflare Worker assets, see wrangler.jsonc)
│   ├── index.html               — entry point: static markup, loads config.js, select.js, ksv.js, app.js
│   ├── config.js                — KSV_VERSION (version source of truth, mirrored from the git tag) and KSV_ARCHIVE
│   ├── select.js                — selection rules, no DOM (window.KSVSelect / module.exports)
│   ├── ksv.js                   — keyboard engine on window.KSV: key data, glyphs, render, keycap preview, all exporters
│   ├── app.js                   — UI shell: UI state, segmented controls, accent, live export preview, export / copy, dynamic favicon
│   ├── styles.css               — all styling, @font-face included
│   ├── fonts/                   — Inter 4.1 ("KSV Inter", 4 weights) and JetBrains Mono (500/600) subsets, OFL licences — generated
│   ├── glyphs.js                — Inter outlines for the flattened SVG text, loaded on the first SVG export — generated
│   ├── _headers                 — production headers: CSP, nosniff, referrer and permissions policies, cache
│   ├── .assetsignore            — dev-only files kept out of the deployment (specimen.*)
│   ├── favicon/                 — static favicon set (PNG 16→512, apple-touch, .svg, site.webmanifest)
│   ├── favicon.ico              — root static icon (the /favicon.ico crawlers fetch by convention)
│   ├── v0/                      — the first prototype, frozen (archived version, listed in KSV_ARCHIVE)
│   └── og-preview.png           — social card (1200×630)
├── tools/
│   ├── tag-release.sh           — cut a milestone: bump KSV_VERSION, fold it into HEAD (amend), annotated tag (never pushes)
│   ├── build-fonts.py           — builds site/fonts/ and site/glyphs.js from the pinned Inter and JetBrains Mono releases
│   ├── serve.py                 — dev server on :8124, with the production headers
│   ├── test-browser.sh          — invisible Helium (headless, own profile and clipboard, port 9334)
│   ├── cdp.mjs                  — drives it: open / eval / click / shot, clipboard granted
│   └── test-live.js             — live checks: PNG ↔ SVG parity, copy, click timing, dim option, CSP, a11y names
├── tests/                       — node --test 'tests/*.test.mjs': selection rules, SVG snapshots (tests/snapshots/)
├── .github/workflows/ci.yml     — node --check + node --test
```

**Key concepts**

- Selection state lives in `state`: `state.sel` (Set of selected key codes: modifiers stack, one activation key at a time, up to 5 logical modifiers), `state.lr` (distinguish left/right modifiers: linked when off, independent with an L/R sub-label when on), `state.hyper` (Caps Lock remapped to a hyperkey ⌃⌥⌘ / ⇧⌃⌥⌘, shown as ❖), `state.dbl` (double-tap a modifier; standalone, can't combine with another double-tap or an activation key). The rules are in `select.js`; a click applies at once and a second click within 220 ms upgrades it to a double-tap.
- `KSV.caps(state)` returns the ordered keycap list used by both the live preview and every exporter. The keyboard export is described once through a painter, rendered on canvas (PNG/JPG/WebP) or as SVG, so the formats can't drift.
- Key labels use Inter (self-hosted "KSV Inter", no kerning) in the DOM and the canvas exports; the SVG export draws the same glyphs as outlines, so no export depends on the OS or viewer font.
- Glyphs (⌘ ⌥ ⇧ arrows, UI icons) are SVG paths in `ICONS` (`ksv.js`), shared by the DOM, the canvas exporters and the SVG export.
- Themes: `THEMES` (`ksv.js`) holds every colour the canvas and the exports paint, dark and light; app.js turns it into CSS variables, the chrome follows `.theme-light`.
- The accent color drives the whole UI via the `--accent` var; `fgFor()` picks legible on-accent text by WCAG contrast. SVG export is always transparent.
- The favicon is static on disk (for crawlers and link previews) and rewritten in-tab by `setFavicon()` to follow the current accent.
