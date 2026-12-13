# 產生 LINE 社群關鍵字預覽頁：k/<slug>/index.html（每頁只有一組 og 標籤，讓 LINE 預覽卡跳出大圖）。
# 新增關鍵字：把 3:4 圖片（建議 1200x1600，JPG/PNG/WebP）放進 k/img/，在 k/keywords.json 加一行，
# 然後在 repo 根目錄執行 python3 scripts/make-line-keyword-pages.py
#
# 依據 2026-12 的 LINE 實測：
# - 3:4 直圖在預覽卡上最大而且不裁；比 3:4 更高的會被裁成 3:4。
# - og:title 和 og:description 都放零寬空白，文字區最矮；不寫說明的話 LINE 會拿網頁內文補上。
# - LINE 的爬蟲不跑 JS，所以全部寫成靜態 HTML、og:image 用完整網址。
import hashlib
import html
import json
import os
import re
import sys

BASE = 'https://twl-benchen.github.io/genshin-impact-search/k/'
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'k')
ZWSP = '​'
MIME = {'.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png', '.webp': 'image/webp'}

try:
    from PIL import Image
except ImportError:  # 沒裝 Pillow 就不寫寬高標籤（實測省略也沒差）
    Image = None


def load():
    with open(os.path.join(ROOT, 'keywords.json'), encoding='utf-8') as fh:
        items = json.load(fh)
    seen = set()
    for it in items:
        slug = it.get('slug', '')
        if not re.fullmatch(r'[a-z0-9][a-z0-9-]*', slug):
            sys.exit(f'slug「{slug}」只能用小寫英文、數字、減號（網址才短）')
        if slug in ('img',) or slug in seen:
            sys.exit(f'slug「{slug}」重複或是保留字')
        seen.add(slug)
        ext = os.path.splitext(it.get('image', ''))[1].lower()
        if ext not in MIME:
            sys.exit(f'{slug}：圖片要是 JPG、PNG 或 WebP')
        if not os.path.isfile(os.path.join(ROOT, 'img', it['image'])):
            sys.exit(f'{slug}：找不到 k/img/{it["image"]}')
    return items


def page(it):
    path = os.path.join(ROOT, 'img', it['image'])
    with open(path, 'rb') as fh:
        ver = hashlib.sha1(fh.read()).hexdigest()[:8]  # 只用在網頁裡的 <img>，避免瀏覽器拿到舊圖
    # og:image 不加 ?v=：正式頁加了查詢字串後 LINE 預覽卡整張空白（2026-12-13），測試頁都沒加。
    # 要換圖就改檔名（例如 demo-2.jpg），LINE 是用網頁網址快取預覽的。
    img_url = f'{BASE}img/{it["image"]}'
    # 不寫 og:url：LINE 可能拿 og:url 當快取鍵，貼 ?v=2 重測時會被導回已快取失敗的原網址。
    page_url = f'{BASE}{it["slug"]}/'
    mime = MIME[os.path.splitext(it['image'])[1].lower()]
    size = ''
    warn = ''
    if Image:
        with Image.open(path) as im:
            w, h = im.size
        size = (f'<meta property="og:image:width" content="{w}">\n'
                f'<meta property="og:image:height" content="{h}">\n')
        if abs(w * 4 - h * 3) > max(w, h) // 50:
            warn = f'（注意：{w}x{h} 不是 3:4，預覽卡可能會裁切或縮小）'
    alt = html.escape(it.get('alt', ''))
    # 沒有 <title>；內文跟實測頁一樣有一行字（og:description 是零寬空白時，LINE 不會拿內文當說明）
    doc = f'''<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<meta property="og:title" content="{ZWSP}">
<meta property="og:description" content="{ZWSP}">
<meta property="og:type" content="website">
<meta property="og:image" content="{img_url}">
<meta property="og:image:secure_url" content="{img_url}">
<meta property="og:image:type" content="{mime}">
{size}<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{img_url}">
<style>html,body{{margin:0;background:#F6F2EA;color:#8a8070;font-family:sans-serif}}img{{display:block;max-width:100%;max-height:92vh;margin:auto}}p{{text-align:center;font-size:13px}}</style>
</head>
<body>
<img src="../img/{html.escape(it['image'])}?v={ver}" alt="{alt}">
<p>{alt or '原神關鍵字圖卡'}</p>
</body>
</html>
'''
    os.makedirs(os.path.join(ROOT, it['slug']), exist_ok=True)
    with open(os.path.join(ROOT, it['slug'], 'index.html'), 'w', encoding='utf-8') as fh:
        fh.write(doc)
    return page_url, warn


def main():
    items = load()
    rows = []
    for it in items:
        url, warn = page(it)
        rows.append((it, url))
        print(f'/{it.get("keyword", "")}  →  {url}{warn}')
    # 清掉 keywords.json 已經沒有的舊頁
    keep = {it['slug'] for it in items} | {'img'}
    for name in os.listdir(ROOT):
        p = os.path.join(ROOT, name)
        if os.path.isdir(p) and name not in keep and os.path.isfile(os.path.join(p, 'index.html')):
            os.remove(os.path.join(p, 'index.html'))
            if not os.listdir(p):
                os.rmdir(p)
            print('已刪除舊頁', name)
    # 清單頁：方便複製網址貼進社群自動回覆（不從網站連過來）
    trs = ''.join(
        f'<tr><td>/{html.escape(it.get("keyword", ""))}</td><td><code>{url}</code></td>'
        f'<td><button data-u="{url}">複製</button> <a href="{url}">開啟</a></td></tr>'
        for it, url in rows)
    index = f'''<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>LINE 社群關鍵字圖卡</title>
<style>
body{{font-family:sans-serif;background:#F6F2EA;color:#3B4255;padding:16px;max-width:900px;margin:auto;line-height:1.5}}
table{{border-collapse:collapse;width:100%}} td{{border-top:1px solid #ddd;padding:8px 6px;vertical-align:top}}
code{{font-size:13px;word-break:break-all}}
</style>
</head>
<body>
<h1>LINE 社群關鍵字圖卡（{len(rows)} 個）</h1>
<p>把網址設成社群「自動回應」的回覆內容，成員打關鍵字時就會跳出預覽大圖。</p>
<table>{trs}</table>
<script>
document.addEventListener('click', function (e) {{
  var u = e.target.getAttribute && e.target.getAttribute('data-u');
  if (!u) return;
  navigator.clipboard.writeText(u).then(function () {{ e.target.textContent = '已複製'; }});
}});
</script>
</body>
</html>
'''
    with open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8') as fh:
        fh.write(index)


if __name__ == '__main__':
    main()
