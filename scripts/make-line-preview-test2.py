# LINE 預覽卡第二輪測試頁 t2/（測完會整個刪掉，不影響 k/ 正式頁）
# 目的：看能不能拿掉預覽卡底部的文字區，以及 4:5、5:6 會不會比 3:4 大。
# 執行：在 repo 根目錄 python3 scripts/make-line-preview-test2.py（需要 Pillow、ffmpeg）
import os
import subprocess
from PIL import Image, ImageDraw, ImageFont

BASE = 'https://twl-benchen.github.io/genshin-impact-search/t2/'
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 't2')
IMG = os.path.join(ROOT, 'img')
ZWSP = '​'
FONT = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'


def font(size):
    try:
        return ImageFont.truetype(FONT, size)
    except OSError:
        return ImageFont.load_default()


def make_image(name, w, h, label, sub):
    """四邊色條（上紅、下綠、左藍、右橘）加每 10% 刻度，看得出有沒有被裁。"""
    im = Image.new('RGB', (w, h), '#F6F2EA')
    d = ImageDraw.Draw(im)
    b = max(12, w // 60)
    d.rectangle([0, 0, w, b], fill='#D94040')
    d.rectangle([0, h - b, w, h], fill='#3BA55C')
    d.rectangle([0, 0, b, h], fill='#3B6FD9')
    d.rectangle([w - b, 0, w, h], fill='#E88A2A')
    f = font(max(18, w // 40))
    for i in range(1, 10):
        y = h * i // 10
        d.line([b, y, b + w // 12, y], fill='#3B4255', width=3)
        d.text((b + w // 12 + 8, y - w // 80), f'{i * 10}%', fill='#3B4255', font=f)
        x = w * i // 10
        d.line([x, b, x, b + h // 16], fill='#3B4255', width=3)
    big = font(w // 6)
    mid = font(w // 16)
    d.text((w // 2, h // 2 - w // 10), label, fill='#3A4357', font=big, anchor='mm')
    d.text((w // 2, h // 2 + w // 14), sub, fill='#8a8070', font=mid, anchor='mm')
    d.text((w // 2, h // 2 + w // 14 + w // 12), f'{w}x{h}', fill='#8a8070', font=mid, anchor='mm')
    im.save(os.path.join(IMG, name), quality=88)


def make_video(name, still):
    """3 秒、720x960 的 H.264 MP4（由同一張圖慢慢縮放），手機都能播。"""
    out = os.path.join(IMG, name)
    subprocess.run([
        'ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', os.path.join(IMG, still),
        '-vf', "scale=720:960,zoompan=z='1+0.002*on':d=90:s=720x960:fps=30",
        '-t', '3', '-c:v', 'libx264', '-profile:v', 'baseline', '-pix_fmt', 'yuv420p',
        '-movflags', '+faststart', '-an', out], check=True)


def head(extra, title=ZWSP, desc=ZWSP, og_type='website'):
    t = f'<meta property="og:title" content="{title}">\n' if title is not None else ''
    s = f'<meta property="og:description" content="{desc}">\n' if desc is not None else ''
    return (f'<meta charset="utf-8">\n'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f'<meta name="robots" content="noindex">\n'
            f'{t}{s}<meta property="og:type" content="{og_type}">\n{extra}')


def og_image(name, w, h):
    u = f'{BASE}img/{name}'
    return (f'<meta property="og:image" content="{u}">\n'
            f'<meta property="og:image:secure_url" content="{u}">\n'
            f'<meta property="og:image:type" content="image/jpeg">\n'
            f'<meta property="og:image:width" content="{w}">\n'
            f'<meta property="og:image:height" content="{h}">\n')


STYLE = ('<style>html,body{margin:0;background:#F6F2EA;color:#8a8070;font-family:sans-serif}'
         'img,video{display:block;max-width:100%;max-height:92vh;margin:auto}'
         'p{text-align:center;font-size:13px}</style>\n')


def write(slug, head_html, body):
    os.makedirs(os.path.join(ROOT, slug), exist_ok=True)
    with open(os.path.join(ROOT, slug, 'index.html'), 'w', encoding='utf-8') as fh:
        fh.write(f'<!DOCTYPE html>\n<html lang="zh-Hant">\n<head>\n{head_html}{STYLE}</head>\n'
                 f'<body>\n{body}\n</body>\n</html>\n')


def main():
    os.makedirs(IMG, exist_ok=True)
    make_image('p1.jpg', 1200, 1600, 'P1', '直接貼圖片網址 3:4')
    make_image('v1.jpg', 1200, 1600, 'V1', '影片卡 og:video 3:4')
    make_image('v2.jpg', 1200, 1600, 'V2', '影片卡 twitter player 3:4')
    make_image('q1.jpg', 1200, 1500, 'Q1', '4:5')
    make_image('q2.jpg', 1200, 1440, 'Q2', '5:6')
    make_image('x1.jpg', 1200, 1600, 'X1', '沒有任何標題和文字 3:4')
    make_video('clip.mp4', 'v1.jpg')
    vid = f'{BASE}img/clip.mp4'

    # V1：og:type=video.other + og:video
    write('v1', head(
        og_image('v1.jpg', 1200, 1600)
        + f'<meta property="og:video" content="{vid}">\n'
        + f'<meta property="og:video:url" content="{vid}">\n'
        + f'<meta property="og:video:secure_url" content="{vid}">\n'
        + '<meta property="og:video:type" content="video/mp4">\n'
        + '<meta property="og:video:width" content="720">\n'
        + '<meta property="og:video:height" content="960">\n',
        og_type='video.other'),
        '<video src="../img/clip.mp4" poster="../img/v1.jpg" controls muted playsinline loop></video>\n<p>V1 影片卡</p>')

    # V2：twitter:card=player（另加 og:video，看 LINE 會不會換版型）
    player = f'{BASE}v2/player.html'
    write('v2', head(
        og_image('v2.jpg', 1200, 1600)
        + f'<meta property="og:video" content="{vid}">\n'
        + '<meta property="og:video:type" content="video/mp4">\n'
        + '<meta name="twitter:card" content="player">\n'
        + f'<meta name="twitter:player" content="{player}">\n'
        + '<meta name="twitter:player:width" content="720">\n'
        + '<meta name="twitter:player:height" content="960">\n'
        + f'<meta name="twitter:player:stream" content="{vid}">\n'
        + '<meta name="twitter:player:stream:content_type" content="video/mp4">\n'
        + f'<meta name="twitter:image" content="{BASE}img/v2.jpg">\n',
        og_type='video.other'),
        '<video src="../img/clip.mp4" poster="../img/v2.jpg" controls muted playsinline loop></video>\n<p>V2 播放器卡</p>')
    with open(os.path.join(ROOT, 'v2', 'player.html'), 'w', encoding='utf-8') as fh:
        fh.write('<!DOCTYPE html>\n<html><head><meta charset="utf-8"><meta name="robots" content="noindex">'
                 '<style>html,body{margin:0;background:#000}video{width:100%;height:100%}</style></head>\n'
                 '<body><video src="../img/clip.mp4" controls autoplay muted playsinline loop></video></body></html>\n')

    # Q1、Q2：4:5、5:6，文字用零寬空白（同 t7）
    write('q1', head(og_image('q1.jpg', 1200, 1500)), '<img src="../img/q1.jpg" alt="Q1">\n<p>Q1 4:5</p>')
    write('q2', head(og_image('q2.jpg', 1200, 1440)), '<img src="../img/q2.jpg" alt="Q2">\n<p>Q2 5:6</p>')

    # X1：沒有 og:title、og:description、<title>，網頁也沒有任何文字（只有圖），看 LINE 還找不找得到字
    write('x1', head(og_image('x1.jpg', 1200, 1600), title=None, desc=None), '<img src="../img/x1.jpg" alt="">')

    rows = [
        ('P1', f'{BASE}img/p1.jpg', '直接貼 .jpg 圖片網址（不是網頁）'),
        ('V1', f'{BASE}v1/', 'og:type=video.other + og:video（mp4）+ 3:4 圖'),
        ('V2', f'{BASE}v2/', 'twitter:card=player + twitter:player + og:video + 3:4 圖'),
        ('Q1', f'{BASE}q1/', '4:5（1200x1500），零寬空白文字'),
        ('Q2', f'{BASE}q2/', '5:6（1200x1440），零寬空白文字'),
        ('X1', f'{BASE}x1/', '3:4，沒有 og:title、og:description、<title>，網頁也沒有文字'),
    ]
    trs = ''.join(f'<tr><td>{a}</td><td><code>{u}</code></td><td>{c}</td>'
                  f'<td><button data-u="{u}">複製</button></td></tr>' for a, u, c in rows)
    with open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8') as fh:
        fh.write(f'''<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>LINE 預覽卡第二輪測試</title>
<style>body{{font-family:sans-serif;background:#F6F2EA;color:#3B4255;padding:16px;max-width:900px;margin:auto;line-height:1.5}}
table{{border-collapse:collapse;width:100%}} td{{border-top:1px solid #ddd;padding:8px 6px;vertical-align:top}}
code{{font-size:13px;word-break:break-all}}</style>
</head>
<body>
<h1>LINE 預覽卡第二輪測試（{len(rows)} 個）</h1>
<p>目標：看能不能拿掉底部文字區，以及 4:5、5:6 會不會比 3:4 大。測完整個 t2/ 會刪掉。</p>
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
''')
    for a, u, c in rows:
        print(a, u, c)


if __name__ == '__main__':
    main()
