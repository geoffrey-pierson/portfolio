import os, json, re

os.chdir(os.path.dirname(os.path.abspath(__file__)))
audio_dir = "audio"
image_dir = "Images"
entries = {}
image_lookup = {}

def clean_danish(filename):
    stem = os.path.splitext(filename)[0]
    stem = re.sub(r'^pronunciation_da_', '', stem, flags=re.IGNORECASE)
    stem = re.split(r'\s*-\s*', stem)[0]  # Strips "-open", "-eel", "-to eat", etc.
    stem = re.sub(r'\d+$', '', stem.replace('_', ' ')).strip()
    return stem

# First pass: index Images/ by cleaned Danish word
if os.path.exists(image_dir):
    for root, _, files in os.walk(image_dir):
        for f in files:
            if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp", ".gif")):
                k = clean_danish(f).lower()
                image_lookup[k] = os.path.join(root, f).replace("\\", "/")

# Second pass: index audio/ and pair matching images
for root, _, files in os.walk(audio_dir):
    category = os.path.relpath(root, audio_dir).replace("\\", "/")
    for f in sorted(files):
        if not f.lower().endswith(".mp3"):
            continue
        danish = clean_danish(f)
        rel_path = os.path.join(root, f).replace("\\", "/")
        if danish not in entries:
            entries[danish] = {
                "danish": danish,
                "category": category,
                "type": "word" if len(danish.split()) <= 2 else "sentence",
                "audio_files": [],
                "image": image_lookup.get(danish.lower(), "")
            }
        entries[danish]["audio_files"].append(rel_path)

with open("forvo_manifest.json", "w", encoding="utf-8") as out:
    json.dump(list(entries.values()), out, ensure_ascii=False, indent=2)

print(f"Mapped {len(entries)} entries ({sum(1 for e in entries.values() if e['image'])} with images)!")
