import os, re, json, base64, urllib.parse

html = open('index.html', encoding='utf-8').read()
icons = json.load(open('danish-icons.json', encoding='utf-8')) if os.path.exists('danish-icons.json') else {}

imgs = {}
if os.path.exists('Images'):
    for f in sorted(os.listdir('Images')):
        if f.lower().endswith('.svg'):
            key = os.path.splitext(f)[0].replace('_', ' ').lower()
            imgs[key] = open('Images/' + f, encoding='utf-8').read()

all_w = set(icons.keys()) | set(imgs.keys())
for r, _, fs in os.walk('audio'):
    for f in fs:
        if f.lower().endswith('.mp3'):
            w = re.sub(r'\d+$', '', re.split(r'\s*-\s*', re.sub(r'^(pronunciation_da_|EL_[A-Z]+_da_|EL_[A-Z]+_)', '', os.path.splitext(f)[0], flags=re.I))[0].replace('_', ' ')).strip().lower()
            if w:
                all_w.add(w)

payload = (
    '<script>'
    'window.INLINE_WORDS=' + json.dumps(sorted(all_w), ensure_ascii=False) + ';'
    'window.INLINE_ICONS=' + json.dumps(icons, ensure_ascii=False) + ';'
    'window.INLINE_IMAGES=' + json.dumps(imgs, ensure_ascii=False) + ';'
    '</script>'
)

hook = """if(window.INLINE_WORDS){
  const ns="http://w3.org";
  for(const w of window.INLINE_WORDS){
    const k=keyOf("da-DK",w),r=getWord(k,"da-DK",w);
    const vis=(window.INLINE_ICONS&&(window.INLINE_ICONS[w]||window.INLINE_ICONS[w.toLowerCase()]))||(window.INLINE_IMAGES&&window.INLINE_IMAGES[w.toLowerCase()]);
    if(vis&&!r.img){
      r.img=vis.startsWith("data:")?vis:(vis.startsWith("<svg")?"data:image/svg+xml;utf8,"+encodeURIComponent(vis):"data:image/svg+xml;utf8,"+encodeURIComponent("<svg xmlns='"+ns+"' viewBox='0 0 120 120'><text x='50%' y='54%' dominant-baseline='middle' text-anchor='middle' font-size='82'>"+vis+"</text></svg>"));
    }
    words.set(k,r);
  }
}"""

out = html.replace('<script>', payload + '\n<script>', 1).replace('await loadForvoManifest();', hook + '\n  if(!window.INLINE_WORDS) await loadForvoManifest();')
open('words_only_claude.html', 'w', encoding='utf-8').write(out)
print(f"Built words_only_claude.html ({os.path.getsize('words_only_claude.html')//1024} KB) with {len(all_w)} words and {len(icons)+len(imgs)} visuals!")