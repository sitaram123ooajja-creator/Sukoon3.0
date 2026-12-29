#!/usr/bin/env python3
"""Good Listner Studio - OPTIONAL local vocal tool (free, runs on YOUR PC).
Demucs (vocal separation) + faster-whisper large-v3 (word timestamps) -> JSON
that you import in the site via  "Sahi shabd > Import JSON".
STATUS: written but NOT TESTED (no model download possible in the build sandbox).

Install (once):  pip install demucs faster-whisper
Use:  python gl_local_vocal_tool.py song.mp3 --lang hi --out song.json
"""
import argparse, json, subprocess, sys, tempfile, pathlib

ap = argparse.ArgumentParser()
ap.add_argument("audio"); ap.add_argument("--lang", default="hi")
ap.add_argument("--out", default="captions.json")
ap.add_argument("--no-separate", action="store_true", help="skip Demucs (clean speech)")
ap.add_argument("--model", default="large-v3")
a = ap.parse_args()

src = pathlib.Path(a.audio)
if not a.no_separate:
    tmp = tempfile.mkdtemp()
    subprocess.run([sys.executable, "-m", "demucs", "--two-stems=vocals", "-o", tmp, str(src)], check=True)
    cand = list(pathlib.Path(tmp).rglob("vocals.wav"))
    if not cand: sys.exit("Demucs vocals.wav not found")
    src = cand[0]

from faster_whisper import WhisperModel
m = WhisperModel(a.model, compute_type="auto")
# no initial_prompt on purpose: prevents words that were never sung from being written
segs, _ = m.transcribe(str(src), language=a.lang, word_timestamps=True,
                       condition_on_previous_text=False, vad_filter=False, beam_size=5)
words = []
for s in segs:
    for w in (s.words or []):
        words.append({"t": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3), "p": round(w.probability, 3)})
json.dump({"words": words}, open(a.out, "w", encoding="utf-8"), ensure_ascii=False)
print(len(words), "words ->", a.out)
