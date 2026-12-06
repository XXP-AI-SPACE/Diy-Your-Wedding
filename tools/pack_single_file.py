"""把原型 + 11 张素材打包成单个自包含 HTML（素材 WebP + base64 内嵌）"""
import re, base64, io, os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # 归档根目录
SRC_HTML = os.path.join(ROOT, 'prototype', 'm0-dev.html')
OUT_HTML = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'assets')

s = open(SRC_HTML, encoding='utf-8').read()

def embed(m):
    rel = m.group(1)          # assets/xxx.png
    name = rel.split('/', 1)[1]
    path = os.path.join(ASSETS, name)
    im = Image.open(path).convert('RGBA')
    # 限制最长边 1200，控制体积
    im.thumbnail((1200, 1200), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, 'WEBP', quality=84, method=6)
    b64 = base64.b64encode(buf.getvalue()).decode('ascii')
    print('%-24s %6d -> %6d' % (name[:22], os.path.getsize(path), len(b64)))
    return "file:'data:image/webp;base64," + b64 + "'"

# 匹配 file:'assets/xxx.png'
s2 = s.replace('<title>【开发版】订婚拼贴 · M0 灰盒原型</title>', '<title>【分享版】订婚拼贴（发给别人用这个）</title>')
s2, n = re.subn(r"file:'(assets/[^']+)'", embed, s2)
print('embedded:', n, 'assets')
open(OUT_HTML, 'w', encoding='utf-8').write(s2)
print('output:', OUT_HTML, os.path.getsize(OUT_HTML), 'bytes')
