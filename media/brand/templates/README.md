# MawjaLab Templates

SVG sources for thumbnails, shorts, lower thirds and chapter cards, copied from the MawjaLab brand workspace (visual-identity guide v1.0 §11, templates #8–#11 — the guide itself is not part of this repository). Workflow per video: copy the SVG, swap text/photo, render — touch nothing else ("build once").

## Editing

1. **Insert photo:** replace `rect#foto-platzhalter` with
   `<image href="foto.jpg" width="…" height="…" preserveAspectRatio="xMidYMid slice"/>` (same dimensions as the rect). Delete the hint-text line.
2. **Title/chip:** change only the `<text>` contents. Rules: max 4 words, no episode numbers, one chip = one search term (brand content rules).
3. **short-hook.svg:** delete the group `g#ui-guides` before export (it only marks the platform UI zones).
4. Chapter cards (`kapitelkarte-*.svg`) are final — do not edit; use the PNGs from `../export/` directly.

## Rendering (headless Chrome, uses the installed Plex fonts)

```bash
cd media/brand/templates
# Thumbnail (1280x720):
google-chrome --headless=new --disable-gpu --hide-scrollbars \
  --window-size=1280,720 --screenshot=out.png "file://$PWD/thumbnail-flagship.svg"
# Short (1080x1920): --window-size=1080,1920
# Chapter card (1920x1080): --window-size=1920,1080
# Lower third (transparent): add --default-background-color=00000000
```

Rendered exports live in `../export/`.
