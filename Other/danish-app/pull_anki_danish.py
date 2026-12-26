import os, re, glob, shutil, sqlite3, json

os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs("Images", exist_ok=True)

# 1. Load your Danish manifest words so German Goethe words are ignored automatically
with open("forvo_manifest.json", "r", encoding="utf-8") as f:
    manifest = json.load(f)
danish_lookup = {x["danish"].lower(): x["danish"] for x in manifest if x["type"] == "word" and not x["image"]}

# 2. Find your Anki profile's collection.anki2 + collection.media
anki_base = os.path.expandvars(r"%APPDATA%\Anki2")
dbs = glob.glob(os.path.join(anki_base, "*", "collection.anki2"))
if not dbs:
    print("Could not find collection.anki2 in", anki_base)
    raise SystemExit

db_path = dbs[0]
media_dir = os.path.join(os.path.dirname(db_path), "collection.media")

# Copy DB to a temp file so it works even if Anki is currently open
tmp_db = "temp_anki.anki2"
shutil.copy2(db_path, tmp_db)

conn = sqlite3.connect(tmp_db)
cur = conn.cursor()
cur.execute("SELECT flds FROM notes")

copied = 0
for (flds,) in cur.fetchall():
    imgs = re.findall(r'<img[^>]+src=["\']([^"\']+)["\']', flds, flags=re.IGNORECASE)
    if not imgs:
        continue
    # Strip HTML tags and Anki field separators (\x1f) to inspect words on the card
    clean_text = re.sub(r'<[^>]+>', ' ', flds.replace('\x1f', ' '))
    tokens = re.findall(r'[a-zA-ZæøåÆØÅ]+(?:\s+[a-zA-ZæøåÆØÅ]+)?', clean_text.lower())
    for tok in tokens:
        tok = tok.strip()
        # Match "hund" or strip "en/et " ("en haj" -> "haj")
        cand = re.sub(r'^(en|et)\s+', '', tok)
        match_key = tok if tok in danish_lookup else (cand if cand in danish_lookup else None)
        if match_key:
            src_img = os.path.join(media_dir, imgs[0])
            if os.path.exists(src_img):
                ext = os.path.splitext(imgs[0])[1].lower()
                dst_img = os.path.join("Images", f"{danish_lookup[match_key]}{ext}")
                if not os.path.exists(dst_img):
                    shutil.copy2(src_img, dst_img)
                    copied += 1
                    print(f"[ANKI -> IMAGES] {danish_lookup[match_key]} <- {imgs[0]}")

conn.close()
os.remove(tmp_db)
print(f"\nDone! Copied {copied} Danish Anki images into Images/ (ignored all German Goethe cards).")
