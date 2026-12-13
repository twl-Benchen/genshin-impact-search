# 產生 t/ 底下的 LINE 連結預覽測試頁（每頁一個網址、一組 og 標籤）與測試圖片。
# 用法：在 repo 根目錄執行 python3 scripts/make-line-preview-test.py
# 需要 Pillow。圖片上的文字只用英數（雲端環境沒有中文字型）。
import html
import os
import random

from PIL import Image, ImageDraw, ImageFont

BASE = 'https://twl-benchen.github.io/genshin-impact-search/t/'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 't')
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

LONG_TITLE = 'LINE 預覽測試：標題很長的時候會顯示幾行，這一句故意寫得比較長，看看會不會被截斷'
LONG_DESC = ('這是說明欄（og:description）。故意寫得很長，用來觀察 LINE 預覽卡最多顯示幾行說明、'
             '什麼時候出現刪節號。原神 Genshin Impact 測試文字，第二句話繼續延長，第三句話再延長一點。')


def font(size):
    return ImageFont.truetype(FONT, size)


def make_image(name, w, h, label, fmt='JPEG', noise=False, quality=88):
    """畫一張測試圖：大字標比例與尺寸，四邊有百分比刻度，被裁切時看得出裁掉多少。"""
    img = Image.new('RGB', (w, h), (246, 242, 234))
    d = ImageDraw.Draw(img)
    # 淡色格線（每 10%）
    for i in range(1, 10):
        x = w * i // 10
        y = h * i // 10
        d.line([(x, 0), (x, h)], fill=(225, 216, 200), width=max(1, w // 400))
        d.line([(0, y), (w, y)], fill=(225, 216, 200), width=max(1, w // 400))
    # 外框：紅（上）綠（下）藍（左）橘（右），看哪一邊被裁掉
    t = max(4, min(w, h) // 40)
    d.rectangle([0, 0, w, t], fill=(220, 50, 50))
    d.rectangle([0, h - t, w, h], fill=(40, 160, 70))
    d.rectangle([0, 0, t, h], fill=(50, 90, 210))
    d.rectangle([w - t, 0, w, h], fill=(240, 150, 30))
    # 刻度數字（10%～90%）
    fs = max(10, min(w, h) // 22)
    f = font(fs)
    ftop = font(max(8, min(fs, w // 30)))  # 窄圖的上方刻度縮小，避免擠在一起
    for i in range(1, 10):
        d.text((t + 4, h * i // 10), f'{i * 10}%', font=f, fill=(90, 90, 110), anchor='lm')
        d.text((w * i // 10, t + 4), f'{i * 10}%', font=ftop, fill=(90, 90, 110), anchor='mt')
    # 中央大字
    bs = max(16, min(w, h) // 5)
    while bs > 16 and d.textlength(label['ratio'], font=font(bs)) > w * 0.8:
        bs -= 4  # 字太長（例如 3:4 WebP）就縮小，避免超出圖片
    big = font(bs)
    mid = font(max(12, min(w, h) // 12))
    cx, cy = w // 2, h // 2
    d.text((cx, cy - min(w, h) // 10), label['ratio'], font=big, fill=(59, 66, 85), anchor='mm')
    d.text((cx, cy + min(w, h) // 10), f'{w}x{h}', font=mid, fill=(59, 66, 85), anchor='mm')
    d.text((cx, cy + min(w, h) // 10 + int(mid.size * 1.4)), label['id'], font=mid, fill=(180, 120, 40), anchor='mm')
    if noise:
        # 加雜訊讓檔案變大（測檔案大小上限）
        rnd = random.Random(1)
        px = img.load()
        for _ in range(w * h // 2):
            x, y = rnd.randrange(w), rnd.randrange(h)
            r, g, b = px[x, y]
            n = rnd.randrange(-60, 60)
            px[x, y] = (max(0, min(255, r + n)), max(0, min(255, g + n)), max(0, min(255, b + n)))
    path = os.path.join(OUT, 'img', name)
    kw = {}
    if fmt == 'JPEG':
        kw = {'quality': quality}
    img.save(path, fmt, **kw)
    return os.path.getsize(path)


# 每個測試：id、說明、圖片（檔名, 寬, 高, 比例文字, 格式, 雜訊, 品質）、文字設定
TESTS = []


def add(tid, group, what, img, text='full', imgsize=True, twitter=True):
    TESTS.append(dict(id=tid, group=group, what=what, img=img, text=text, imgsize=imgsize, twitter=twitter))


# A. 比例（寬 1200 左右，完整標題＋說明）
ratios = [
    ('w3', '3:1', 1500, 500), ('w2', '2:1', 1200, 600), ('r1', '1.91:1', 1200, 628),
    ('r2', '16:9', 1200, 675), ('r3', '4:3', 1200, 900), ('r4', '1:1', 1200, 1200),
    ('r5', '3:4', 1200, 1600), ('r6', '2:3', 1200, 1800), ('r7', '9:16', 1080, 1920),
    ('r8', '1:2', 1000, 2000), ('r9', '1:3', 800, 2400), ('r10', '1:4', 700, 2800),
]
for tid, ratio, w, h in ratios:
    add(tid, 'A 比例', f'{ratio}（{w}×{h}），完整標題＋說明', (f'{tid}.jpg', w, h, ratio, 'JPEG', False, 88))

# B. 像素大小（固定 3:4，完整標題＋說明）
sizes = [
    ('s1', 150, 200, False, 88, '很小 150×200'),
    ('s2', 300, 400, False, 88, '小 300×400'),
    ('s3', 600, 800, False, 88, '中 600×800'),
    ('s4', 2400, 3200, False, 88, '大 2400×3200'),
    ('s5', 3000, 4000, True, 80, '大檔約 4 MB（3000×4000）'),
    ('s6', 3600, 4800, True, 90, '大檔約 8 MB（3600×4800）'),
]
for tid, w, h, noise, q, what in sizes:
    add(tid, 'B 尺寸', f'3:4 {what}', (f'{tid}.jpg', w, h, '3:4', 'JPEG', noise, q))

# C. 圖片格式（3:4 1200×1600）
add('f1', 'C 格式', '3:4 PNG', ('f1.png', 1200, 1600, '3:4 PNG', 'PNG', False, 0))
add('f2', 'C 格式', '3:4 WebP', ('f2.webp', 1200, 1600, '3:4 WebP', 'WEBP', False, 0))
add('f3', 'C 格式', '3:4 JPG，但不寫 og:image:width/height', ('f3.jpg', 1200, 1600, '3:4', 'JPEG', False, 88), imgsize=False)

# D. 文字（全部用同一張 3:4 1200×1600 的圖，只換文字寫法）
texts = [
    ('t1', 'full', '長標題＋長說明'),
    ('t2', 'short', '短標題「原神」，沒有說明'),
    ('t3', 'titletag', '沒有 og:title，只有 <title>，沒有說明'),
    ('t4', 'none', '完全沒有標題（沒有 og:title 也沒有 <title>），沒有說明'),
    ('t5', 'empty', 'og:title 是空字串，沒有說明'),
    ('t6', 'space', 'og:title 是一個空白，沒有說明'),
    ('t7', 'zwsp', 'og:title 是零寬空白（看不見的字），og:description 也是零寬空白'),
    ('t8', 'dot', 'og:title 是一個點「.」，沒有說明'),
    ('t9', 'metadesc', '短標題，沒有 og:description 但有 meta description'),
    ('t10', 'notwitter', '長標題＋長說明，但沒有 twitter 標籤'),
]
for tid, mode, what in texts:
    add(tid, 'D 文字', what, ('t.jpg', 1200, 1600, '3:4 text', 'JPEG', False, 88), text=mode,
        twitter=(mode != 'notwitter'))

# E. 組合（細長圖＋最少文字）
add('c1', 'E 組合', '9:16 ＋ 完全沒有標題和說明', ('c1.jpg', 1080, 1920, '9:16', 'JPEG', False, 88), text='none')
add('c2', 'E 組合', '1:2 ＋ 完全沒有標題和說明', ('c2.jpg', 1000, 2000, '1:2', 'JPEG', False, 88), text='none')
add('c3', 'E 組合', '1:1 ＋ 零寬空白標題', ('c3.jpg', 1200, 1200, '1:1', 'JPEG', False, 88), text='zwsp')


def head_tags(t, img_url, w, h, mime):
    mode = t['text']
    page_url = BASE + t['id'] + '/'
    lines = []
    title_tag = None
    og_title = None
    og_desc = None
    meta_desc = None
    if mode in ('full', 'notwitter'):
        title_tag = og_title = LONG_TITLE
        og_desc = LONG_DESC
    elif mode == 'short':
        title_tag = og_title = '原神'
    elif mode == 'titletag':
        title_tag = '原神'
    elif mode == 'none':
        pass
    elif mode == 'empty':
        og_title = ''
    elif mode == 'space':
        og_title = ' '
    elif mode == 'zwsp':
        og_title = og_desc = '​'
    elif mode == 'dot':
        og_title = '.'
    elif mode == 'metadesc':
        title_tag = og_title = '原神'
        meta_desc = LONG_DESC
    if title_tag is not None:
        lines.append(f'<title>{html.escape(title_tag)}</title>')
    if meta_desc is not None:
        lines.append(f'<meta name="description" content="{html.escape(meta_desc)}">')
    if og_title is not None:
        lines.append(f'<meta property="og:title" content="{html.escape(og_title)}">')
    if og_desc is not None:
        lines.append(f'<meta property="og:description" content="{html.escape(og_desc)}">')
    lines.append('<meta property="og:type" content="website">')
    lines.append(f'<meta property="og:url" content="{page_url}">')
    lines.append(f'<meta property="og:image" content="{img_url}">')
    lines.append(f'<meta property="og:image:secure_url" content="{img_url}">')
    lines.append(f'<meta property="og:image:type" content="{mime}">')
    if t['imgsize']:
        lines.append(f'<meta property="og:image:width" content="{w}">')
        lines.append(f'<meta property="og:image:height" content="{h}">')
    if t['twitter']:
        lines.append('<meta name="twitter:card" content="summary_large_image">')
        lines.append(f'<meta name="twitter:image" content="{img_url}">')
    return '\n'.join(lines)


def main():
    os.makedirs(os.path.join(OUT, 'img'), exist_ok=True)
    made = {}
    rows = []
    for t in TESTS:
        name, w, h, ratio, fmt, noise, q = t['img']
        if name not in made:
            made[name] = make_image(name, w, h, {'ratio': ratio, 'id': t['id'] if name != 't.jpg' else 'text test'},
                                    fmt=fmt, noise=noise, quality=q)
        size = made[name]
        mime = {'JPEG': 'image/jpeg', 'PNG': 'image/png', 'WEBP': 'image/webp'}[fmt]
        img_url = BASE + 'img/' + name
        page_url = BASE + t['id'] + '/'
        page = f'''<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
{head_tags(t, img_url, w, h, mime)}
</head>
<body style="font-family:sans-serif;background:#F6F2EA;color:#3B4255;padding:16px;max-width:720px;margin:auto">
<p><a href="../">← 全部測試</a></p>
<h1 style="font-size:20px">{t['id']}：{html.escape(t['what'])}</h1>
<p>圖片 {w}×{h}，{fmt}，{size / 1048576:.2f} MB</p>
<img src="img/{name}" alt="" style="max-width:100%;height:auto;border:1px solid #ccc">
</body>
</html>
'''
        page = page.replace('src="img/', 'src="../img/')
        os.makedirs(os.path.join(OUT, t['id']), exist_ok=True)
        with open(os.path.join(OUT, t['id'], 'index.html'), 'w', encoding='utf-8') as fh:
            fh.write(page)
        rows.append((t, page_url, w, h, size))

    # 索引頁
    groups = []
    for t, url, w, h, size in rows:
        if not groups or groups[-1][0] != t['group']:
            groups.append((t['group'], []))
        groups[-1][1].append((t, url, w, h, size))
    body = []
    for g, items in groups:
        body.append(f'<h2>{html.escape(g)}</h2><table>')
        for t, url, w, h, size in items:
            body.append(
                f'<tr><td><b>{t["id"]}</b></td><td>{html.escape(t["what"])}<br>'
                f'<small>{w}×{h}・{size / 1048576:.2f} MB</small></td>'
                f'<td><code>{url}</code><br><button data-u="{url}">複製網址</button> '
                f'<a href="{url}">開啟</a></td></tr>')
        body.append('</table>')
        body.append('<details><summary>這一組的網址（一次全部複製）</summary><textarea readonly rows="8">'
                    + '\n'.join(u for _, u, *_ in items) + '</textarea></details>')
    index = f'''<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>LINE 預覽卡測試</title>
<style>
body{{font-family:sans-serif;background:#F6F2EA;color:#3B4255;padding:16px;max-width:900px;margin:auto;line-height:1.5}}
table{{border-collapse:collapse;width:100%}} td{{border-top:1px solid #ddd;padding:8px 6px;vertical-align:top}}
code{{font-size:12px;word-break:break-all}} textarea{{width:100%;font-size:12px}}
button{{margin-top:4px}}
</style>
</head>
<body>
<h1>LINE 預覽卡測試（{len(rows)} 頁）</h1>
<p>每個網址單獨貼成一則訊息（一則訊息裡有好幾個網址時，LINE 只顯示第一個的預覽）。
貼到 Keep 筆記、自己的聊天室或社群都可以，截圖時把預覽卡整張拍進去。</p>
<p>圖片四邊有色條：上紅、下綠、左藍、右橘，旁邊有 10%～90% 刻度；少了哪個顏色就是那一邊被裁掉，刻度看得出裁掉多少。</p>
<p>LINE 會快取預覽。如果同一個網址想重測，在網址後面加 <code>?v=2</code>、<code>?v=3</code>…當成新網址。</p>
{''.join(body)}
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
    with open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8') as fh:
        fh.write(index)
    total = sum(made.values())
    print(len(rows), 'pages,', len(made), 'images,', f'{total / 1048576:.1f} MB')
    for n, s in made.items():
        print(n, f'{s / 1048576:.2f} MB')


if __name__ == '__main__':
    main()
