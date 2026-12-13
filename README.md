# Keyboard Shortcut Viewer

Pick any keyboard shortcut, on a MacBook or a Windows / Linux laptop, QWERTY or AZERTY, and export it as a clean image: the full keyboard or compact keycaps, in PNG, JPG, WebP or SVG.

Live at https://ksv.trgnn.com/.

## Run it locally

```sh
python3 tools/serve.py          # http://localhost:8124/, with the production headers
node --test 'tests/*.test.mjs'  # selection rules and SVG snapshots
```

No install, no build step: the site is plain files in `site/`.
