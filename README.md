# Good Listner Studio

Static HTML/CSS/JS video studio (poetry captions, motion graphics, keyframes, stickers, GSAP effects, MP4 export).
No framework, no build step, no server. Works offline after first load (service worker).

## Run
- Locally: `python3 -m http.server 8000` in this folder → open http://localhost:8000 (Chrome/Edge recommended).
- GitHub Pages (first-time setup): open your repository → **Settings → Pages** → under **Build and deployment**, set **Source = GitHub Actions** → save. Then open **Actions** and run **Deploy Good Listner Studio to GitHub Pages** (or push to `main` / `master`).
  > Upload the project contents with their folders (`stickers/`, `vendor/`, `.github/`) intact. `index.html` must be at the repository root. If Pages has not been enabled in Settings, the setup step can fail with `404 Not Found`.
- Groq API key (captions): paste it into the box inside the site (stored in your browser only). **No key is stored in this repo.**

## New in v25 — Smart Visual Timeline (tab "🎞 Smart")
1. Upload audio/video (master timeline).  2. Press **📸 INSTAGRAM REELS FULL SCREEN** (1080×1920, 9:16, 30 fps).
3. **Folder chuniye** → pick one folder with images/videos + `visual-timing.json` (or `.csv`).  4. Check the import preview → **Timeline par lagao**.
5. Preview → Export. Examples: `examples/`. Full details: `CHANGELOG.md`, `docs/TEST-REPORT-v25.txt`.

Supported: PNG JPG JPEG WEBP BMP AVIF, GIF (first frame only), MP4 MOV(H.264) WebM (muted; the uploaded audio is the soundtrack).
13 motion presets, per-visual keyframes (X, Y, scale, rotation, opacity, blur, crop) with linear/ease-in/ease-out/ease-in-out, contain/cover/stretch fit,
blur/black/white background fill, safe-area guides, 7 timeline lanes, drag/resize/scrub, frame stepping, global + per-visual ON/OFF.

## Files
`index.html` app • `sw.js` offline cache • `vendor/` GSAP (see `docs/GSAP-LICENSE-NOTE.txt`) • `stickers/` • `font-*.woff2` • `examples/` • `tests/` (dev only) • `tools/` (optional local vocal tool, untested) • `docs/`

## Licences
GSAP: GreenSock Standard "No Charge" licence (not MIT; read `docs/GSAP-LICENSE-NOTE.txt`). Stickers/fonts: `docs/STICKER-LICENSES.txt`, `docs/FONT-LICENSES.txt`.
The Smart Visual Timeline engine is the project's own code and does **not** use GSAP.
