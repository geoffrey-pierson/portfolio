import os, json, re, shutil, webbrowser, urllib.request, urllib.parse

os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs("Images", exist_ok=True)
lineup_dir = "Images_Lineup"

if os.path.exists(lineup_dir):
    shutil.rmtree(lineup_dir)
os.makedirs(lineup_dir, exist_ok=True)

with open("image_queries.json", "r", encoding="utf-8") as f:
    queries = json.load(f)

headers = {"User-Agent": "DanishImmersionStudyApp/1.0"}
gh_host = ".".join(["raw", "githubusercontent", "com"])

print("Downloading OpenMoji cartoon index...")
index_url = f"https://{gh_host}/hfg-gmuend/openmoji/master/data/openmoji.json"
req = urllib.request.Request(index_url, headers=headers)
with urllib.request.urlopen(req, timeout=20) as resp:
    emojis = json.loads(resp.read().decode("utf-8"))

catalog = []
for e in emojis:
    if e.get("skintone"):
        continue
    ann = e.get("annotation", "").lower()
    tags = [t.strip().lower() for t in (e.get("tags", "") + "," + e.get("openmoji_tags", "")).split(",") if t.strip()]
    words = set(re.findall(r"[a-z]+", ann)) | set(tags)
    catalog.append((e["hexcode"], ann, words, tags))

lineup = []
for danish, query in queries.items():
    if not query or not query.strip():
        continue
    if any(os.path.exists(os.path.join("Images", f"{danish}{ext}")) for ext in (".jpg", ".png", ".svg")):
        continue

    q_tokens = [w for w in re.findall(r"[a-z]+", query.lower()) if w not in ("a", "an", "the", "of", "on", "in", "with", "at")]
    if not q_tokens:
        continue

    best_hex = None
    best_score = 0
    best_ann = ""
    for hexcode, ann, words, tags in catalog:
        score = 0
        for t in q_tokens:
            if ann == t:
                score += 10
            elif t in words:
                score += 4
        if q_tokens[-1] in words:
            score += 3
        if score > best_score:
            best_score = score
            best_hex = hexcode
            best_ann = ann

    if best_hex and best_score >= 4:
        svg_url = f"https://{gh_host}/hfg-gmuend/openmoji/master/color/svg/{best_hex}.svg"
        try:
            sreq = urllib.request.Request(svg_url, headers=headers)
            with urllib.request.urlopen(sreq, timeout=15) as sresp:
                svg_bytes = sresp.read()
            idx = len(lineup) + 1
            fname = f"{idx:03d}_{danish}.svg"
            with open(os.path.join(lineup_dir, fname), "wb") as out:
                out.write(svg_bytes)
            lineup.append({"num": idx, "danish": danish, "query": best_ann, "orig": query, "file": fname})
            print(f"[{idx:03d}] {danish} <- {best_ann}")
        except Exception as err:
            print(f"[ERR] {danish}: {err}")
    else:
        print(f"[MISS] {danish} ({query})")

if not lineup:
    print("No new cartoon SVGs fetched.")
    raise SystemExit

cards_html = "\n".join(
    f'<div class="card"><div class="num">#{item["num"]}</div>'
    f'<img src="{lineup_dir}/{urllib.parse.quote(item["file"])}">'
    f'<div class="w">{item["danish"]}</div>'
    f'<div class="sub">{item["orig"]} &rarr; {item["query"]}</div></div>'
    for item in lineup
)
html_page = f"""<!doctype html><html><head><meta charset="utf-8"><title>Cartoon SVG Lineup (Keep Mode)</title>
<style>
body{{font-family:system-ui,sans-serif;background:#111820;color:#e6edf3;padding:20px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(185px,1fr));gap:14px}}
.card{{background:#1b2430;border:1px solid #303d4d;border-radius:10px;padding:10px;text-align:center;position:relative}}
.num{{position:absolute;top:8px;left:8px;background:#2ea043;color:#fff;font-weight:700;padding:2px 8px;border-radius:6px;font-size:14px}}
img{{width:100%;height:125px;object-fit:contain;background:#f4f6f8;border-radius:6px;padding:8px;box-sizing:border-box}}
.w{{margin-top:8px;font-size:18px;font-weight:600}}
.sub{{margin-top:4px;font-size:12px;color:#8b949e}}
</style></head><body><h2>OpenMoji Cartoon Lineup — Enter ONLY the green # numbers you want to KEEP</h2><div class="grid">{cards_html}</div></body></html>"""

preview_path = os.path.abspath("lineup_preview.html")
with open(preview_path, "w", encoding="utf-8") as f:
    f.write(html_page)

webbrowser.open("file:///" + preview_path.replace("\\", "/"))

print("\n=== CARTOON LINEUP READY IN YOUR BROWSER ===")
raw = input("Enter ONLY the numbers you want to KEEP (comma/space separated, e.g. 1 5 7 10, or type ALL): ").strip()
if raw.upper() == "ALL":
    keeps = {str(item["num"]) for item in lineup}
else:
    keeps = set(x.strip().lower() for x in raw.replace(",", " ").split() if x.strip())

kept = 0
for item in lineup:
    if str(item["num"]) in keeps or item["danish"].lower() in keeps:
        shutil.move(os.path.join(lineup_dir, item["file"]), os.path.join("Images", f"{item['danish']}.svg"))
        kept += 1
        print(f"  [KEPT] #{item['num']} {item['danish']}")

shutil.rmtree(lineup_dir, ignore_errors=True)
os.remove(preview_path)
print(f"\nDone! Moved {kept} approved cartoon SVGs into Images/ and discarded the rest.")
