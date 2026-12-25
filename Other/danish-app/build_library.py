import os, json, re

audio_dir = "audio"
image_dir = "images"
entries = {}
image_lookup = {}

# First pass: scan sibling 'images/' folder
if os.path.exists(image_dir):
    for root, _, files in os.walk(image_dir):
        for f in files:
            if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp", ".gif")):
                stem = os.path.splitext(f)[0]
                clean = re.sub(r'^pronunciation_da_', '', stem, flags=re.IGNORECASE)
                clean = re.sub(r'\d+$', '', clean.replace('_', ' ')).strip().lower()
                rel_path = os.path.join(root, f).replace("\\", "/")
                image_lookup[clean] = rel_path

# Second pass: scan 'audio/' subfolders and link matching images
for root, _, files in os.walk(audio_dir):
    category = os.path.relpath(root, audio_dir).replace("\\", "/")
    for f in sorted(files):
        if not f.lower().endswith(".mp3"):
            continue
        stem = os.path.splitext(f)[0]
        clean = re.sub(r'^pronunciation_da_', '', stem, flags=re.IGNORECASE)
        text = clean.replace('_', ' ').strip()
        base_key = re.sub(r'\d+$', '', text).strip()
        rel_path = os.path.join(root, f).replace("\\", "/")

        if base_key not in entries:
            entries[base_key] = {
                "danish": base_key,
                "category": category,
                "type": "word" if len(base_key.split()) <= 2 else "sentence",
                "audio_files": [],
                "image": image_lookup.get(base_key.lower(), "")
            }
        entries[base_key]["audio_files"].append(rel_path)

with open("forvo_manifest.json", "w", encoding="utf-8") as out:
    json.dump(list(entries.values()), out, ensure_ascii=False, indent=2)

print(f"Mapped {len(entries)} entries ({sum(1 for e in entries.values() if e['image'])} with images)!")
