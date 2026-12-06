# -*- coding: utf-8 -*-
"""调整白色桌子右下角桌布：内收卷曲团 → 自然垂坠 + 略向外。
用局部位移场 remap，把右下角区域的采样源向左上偏移，使内容右下延展。
"""
import numpy as np, cv2
from PIL import Image

SRC = r"F:\工作之后\5-AI产品经理\订婚拼贴_M0\assets_v4\白色桌子_宫崎骏透明底.png"
OUT = r"F:\工作之后\5-AI产品经理\订婚拼贴_M0\assets_v4\白色桌子_宫崎骏透明底.png"

a = np.asarray(Image.open(SRC).convert('RGBA'))
H, W = a.shape[:2]

def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t*t*(3 - 2*t)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

# 影响区：右下角 x>=1180, y>=700
wx = smoothstep(1180, 1460, xx)
wy = smoothstep(700, 960, yy)
w = (wx * wy).astype(np.float32)

# 位移强度：向右推 + 向下延展
DX = 55   # 向外（右）
DY = 75   # 向下垂坠
map_x = (xx - DX * w).astype(np.float32)
map_y = (yy - DY * w).astype(np.float32)

out = cv2.remap(a, map_x, map_y, cv2.INTER_CUBIC,
                borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
Image.fromarray(out).save(OUT)
print("table reshaped:", out.shape, "max w:", float(w.max()))

# 验证图
bg = Image.new('RGB', (W, H), (150, 40, 45))
bg.paste(Image.fromarray(out), (0, 0), Image.fromarray(out))
bg.save(r"F:\工作之后\5-AI产品经理\.workbuddy\table_reshaped_check.png")
