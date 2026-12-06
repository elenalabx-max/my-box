"""從主站（藍白配色）產生栗子饅頭配色版到 kuri/ 資料夾。

用法：在這個資料夾執行  python build_kuri.py
主站改版後重跑一次，再到 kuri/ 資料夾 commit + push 即可。
栗子版用獨立的資料庫與快取名稱，和主站同網域也不會互相影響。
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'kuri'
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'

# 藍白 → 栗子色 / 焦糖 / 奶油
COLORS = {
    '#7fb6ea': '#c98d55',   # 主色
    '#4f8fd0': '#9a6235',   # 深色字
    '#e6f1fc': '#f6e7d4',   # 淺底
    '#f3f8fe': '#fbf3e8',   # 更淺底
    '#9cc7f0': '#ddb07c',   # 標題漸層
    '#e9f2fc': '#f3e6d3',   # 背景圓點
    '#cfe3f8': '#ecd3b5',
    '#c9d7e8': '#e2cdb3',
    '#b5c4d8': '#cdb293',
    '#b9d3ee': '#dfc3a0',
    '#a9c6e6': '#d6b791',
    '#c9dcf2': '#ead8c0',
    '#d6dfea': '#e6d8c6',
    '#e3eaf3': '#eee2d2',
    '#8a96a8': '#9a8b7a',
    '#3d4a5c': '#4f4036',
    '#5a6a80': '#6e5a48',
    '#b5c2d2': '#cbb8a3',
    '#a9b6c6': '#bba792',
    'rgba(79,143,208,': 'rgba(154,98,53,',
    'rgba(61,74,92,': 'rgba(79,64,54,',
    'rgba(40,55,75,': 'rgba(60,45,35,',
}

# 程式設定：獨立資料庫、偏好設定、最愛角色
CODE = [
    ("indexedDB.open('chiikawa-box',1)", "indexedDB.open('chiikawa-box-kuri',1)"),
    ("'cb-sort'", "'kb-sort'"),
    ("'cb-view'", "'kb-view'"),
    ("const FAV_DEFAULT='小八貓';", "const FAV_DEFAULT='栗子饅頭';"),
]

ICON_BG = ('#dcab72', '#b7783f')   # 圖示背景漸層
ICON_LINE = '#fffaf0'              # 圖示線條


def sub_all(text, pairs, name):
    for a, b in pairs:
        n = text.count(a)
        if n == 0:
            sys.exit(f'[{name}] 找不到：{a}')
        text = text.replace(a, b)
    return text


def main():
    OUT.mkdir(exist_ok=True)
    (OUT / 'icons').mkdir(exist_ok=True)

    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    html = sub_all(html, CODE, 'index.html')
    for a, b in COLORS.items():
        html = re.sub(re.escape(a), b, html, flags=re.I)
    (OUT / 'index.html').write_text(html, encoding='utf-8')

    man = json.loads((ROOT / 'manifest.webmanifest').read_text(encoding='utf-8'))
    man['theme_color'] = COLORS['#7fb6ea']
    (OUT / 'manifest.webmanifest').write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding='utf-8')

    sw = (ROOT / 'sw.js').read_text(encoding='utf-8')
    ver = re.search(r"const CACHE = PREFIX \+ 'v(\d+)';", sw).group(1)
    sw = sub_all(sw, [("const PREFIX = 'chiikawa-box-';", "const PREFIX = 'kuri-box-';")], 'sw.js')
    (OUT / 'sw.js').write_text(sw, encoding='utf-8')

    # 圖示：同一張 SVG 換顏色
    svg = (ROOT / 'icons' / 'icon.svg').read_text(encoding='utf-8')
    svg = sub_all(svg, [('#86bdee', ICON_BG[0]), ('#5b97db', ICON_BG[1])], 'icon.svg')
    svg = svg.replace('#ffffff', ICON_LINE)
    (OUT / 'icons' / 'icon.svg').write_text(svg, encoding='utf-8')
    render_png(svg)

    readme = (ROOT / 'README.md').read_text(encoding='utf-8')
    readme = readme.replace('# 吉伊卡哇收藏盒', '# 吉伊卡哇收藏盒（栗子饅頭配色）', 1)
    readme = readme.replace('最愛角色預設為「小八貓」', '最愛角色預設為「栗子饅頭」')
    (OUT / 'README.md').write_text(readme, encoding='utf-8')
    print(f'完成：kuri/（快取版本 v{ver}）')


def render_png(svg):
    from PIL import Image
    tmp = OUT / '_render.html'
    png = OUT / '_render.png'
    tmp.write_text('<!DOCTYPE html><html><body style="margin:0">' + svg + '</body></html>', encoding='utf-8')
    prof = OUT / '_chrome_prof'
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', f'--user-data-dir={prof}',
                    '--window-size=1024,1024', '--hide-scrollbars', '--force-device-scale-factor=1',
                    f'--screenshot={png}', tmp.as_uri()], check=True, capture_output=True, timeout=90)
    src = Image.open(png).convert('RGB')
    for n in (180, 192, 512):
        src.resize((n, n), Image.LANCZOS).save(OUT / 'icons' / f'icon-{n}.png', optimize=True)
    bg = src.resize((512, 512), Image.LANCZOS)
    bg.paste(src.resize((420, 420), Image.LANCZOS), (46, 46))
    bg.save(OUT / 'icons' / 'icon-maskable-512.png', optimize=True)
    tmp.unlink()
    png.unlink()
    shutil.rmtree(prof, ignore_errors=True)


if __name__ == '__main__':
    main()
