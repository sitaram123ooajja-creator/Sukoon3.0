## v26
- Caption engine: pacing/timeout/cancel/resume/offline recovery, no silent free-engine download, new Caption quality settings (Language incl. Auto Detect, Accuracy, Processing, Word Sync), missing-word reconcile, duplicate guard. See docs/CAPTION-ENGINE-ROOT-CAUSE-v26.txt
- AI Image Visuals (Pixazo) in the Smart Timeline tab via a secure Cloudflare Worker proxy (separate ZIP). No key in the website. See docs/PIXAZO-VERIFIED.md
- Project files gain an optional 'pix' block (old projects still open). Service Worker cache gl-v26.

# Changelog
## v25.1 — QC pass
- Fixed ~98 ms video-behind-audio skew in the MediaRecorder export (A/V sync offset, default 95 ms, adjustable in the Smart tab). Measured: mean 98 ms -> -1 ms.
- Service-worker cache gl-v25b. GSAP licence note rewritten after re-reading the licence page (no compliance claim). Detailed test report in docs/.
## v25 — Smart Visual Timeline Automation
Added (all in `index.html`, existing architecture kept — canvas 2D, same `frame()`, same MediaRecorder/WebCodecs export):
- Folder import (`webkitdirectory`), multi-file fallback, Chrome "live folder" (File System Access API; Re-Scan reads the folder again).
- `visual-timing.json` / `.csv` manifest: seconds / milliseconds / frames, `mm:ss.ms`, sequential `duration` mode, path or filename matching,
  validation (missing asset, duplicate filename, ambiguous match, negative/invalid/reversed times, unsupported files, unlisted files → staging). No timing is ever guessed; optional explicit Auto-distribute.
- 13 deterministic motion presets (pure functions of time), enable/disable per visual and globally, intensity, speed, effect duration, start/end animation + durations, bulk apply.
- Per-visual keyframes (X, Y, scale, rotation, opacity, blur, crop) with linear/ease-in/ease-out/ease-in-out; auto-generate (bake) keyframes from a preset.
- Fit modes contain / cover (+X/Y/zoom reposition) / stretch, blurred or solid background fill, crop.
- INSTAGRAM REELS FULL SCREEN preset (1080×1920, 30 fps, full-resolution preview) + safe-area guides (preview only).
- Timeline lanes: Audio (waveform), Background, Imported, Motion Graphics, Keyframes, Stickers, Captions; zoom, drag/resize with frame snap, scrub, frame step.
- Controls: Imported Visuals / Motion Graphics / Keyframes / Stickers / Background Effects / Auto Transitions ON-OFF; Replace Folder, Re-Scan, Clear, Auto Arrange, Auto Apply/Reset Effects, Preview All, Export (High/Standard/Fast).
- Audio is the master clock; beyond-audio warning + explicit Trim-to-audio; audio replacement re-validates and flags conflicts.
- Lazy decode (≤2400 px bitmaps), thumbnails, releases far-away media; assets cached in IndexedDB; metadata saved in project JSON.
- Service-worker cache `gl-v25`.
Earlier: v24 vocal caption engine + GSAP fixes, v23 GSAP, v22 sticker engine, v21 stickers.
