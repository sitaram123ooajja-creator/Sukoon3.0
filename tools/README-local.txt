OPTIONAL local tool (free). STATUS: NOT TESTED by the builder (no model download in sandbox).
1) pip install demucs faster-whisper   (ffmpeg needed)
2) python gl_local_vocal_tool.py gaana.mp3 --lang hi --out gaana.json
3) Site me: Caption -> "Sahi shabd" box -> Import JSON -> gaana.json
Low-confidence words (p<0.5) site me ⚠ uncertain mark hote hain.
Use --no-separate for clean speech without music.
