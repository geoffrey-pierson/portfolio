import os
import json
import re

AUDIO_DIR = "audio/elevenlabs_thomas_hansen"
OUTPUT_FILE = "words.json"

entries = []

for fname in sorted(os.listdir(AUDIO_DIR)):
    if not fname.endswith(".mp3"):
        continue
    # Extracts 'dag' from 'EL_TH_da_dag-day.mp3'
    match = re.match(r"^EL_TH_da_([^-]+)-(.+)\.mp3$", fname)
    danish_word = match.group(1) if match else fname.replace(".mp3", "")
    
    entries.append({
        "word": danish_word,
        "audio": f"{AUDIO_DIR}/{fname}",
        "image": f"images/{danish_word}.jpg"  # Placeholder path for your pictures
    })

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(entries, f, ensure_ascii=False, indent=2)

print(f"Created {OUTPUT_FILE} with {len(entries)} words.")