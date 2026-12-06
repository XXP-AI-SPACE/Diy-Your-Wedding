# -*- coding: utf-8 -*-
"""精细抠图 v8（最终版）：v3 连通域框架 + 中性色判据。
关键发现：棋盘格是中性灰白(R-B≈0)，米白/暖色主体 R-B≈20-40。
用"低饱和 AND 中性(|R-B|小 AND |G-B|小)"区分，暖色主体完整保留，
网格线清除干净。这是通用判据，对全部 9 张素材生效。"""
import os, glob
import numpy as np
import cv2
from PIL import Image

SRC = r"F:\工作之后\5-AI产品经理\订婚拼贴_M0\assets"
OUT = r"F:\工作之后\5-AI产品经理\订婚拼贴_M0\assets_clean_v8"
os.makedirs(OUT, exist_ok=True)


def process(path):
    im = Image.open(path).convert("RGBA")
    rgb = np.asarray(im.convert("RGB"), dtype=np.float32)
    H, W = rgb.shape[:2]
    R, G, B = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    br = rgb.mean(axis=2)
    mx = rgb.max(axis=2); mn = rgb.min(axis=2)
    sat = mx - mn
    # 中性度：棋盘格 R≈G≈B；暖色主体 R-B 明显为正
    neutral = (np.abs(R - B) <= 12) & (np.abs(G - B) <= 10)

    # 1) 棋盘格候选：高亮 + 低饱和 + 中性
    cand = ((br >= 203) & (sat <= 26) & neutral).astype(np.uint8)
    cand = cv2.morphologyEx(cand, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))

    # 2) 连通域：触边的大块 = 背景
    n, labels, stats, _ = cv2.connectedComponentsWithStats(cand, 8)
    edge = set(labels[0, :]) | set(labels[-1, :]) | set(labels[:, 0]) | set(labels[:, -1])
    edge.discard(0)
    # 暗格像素（中性 + 亮度 218-242）
    darkgrid = ((br >= 215) & (br <= 242) & (sat <= 22) & neutral).astype(np.uint8)

    bg = np.zeros((H, W), np.uint8)
    for lab in edge:
        comp = (labels == lab)
        area = int(stats[lab, cv2.CC_STAT_AREA])
        if area < 30:
            continue
        dr = float(darkgrid[comp].mean()) if area else 0
        if dr >= 0.05 or area > W * H * 0.30:
            bg[comp] = 255
    # 内部空腔（被主体包围的中性棋盘格）
    for lab in range(1, n):
        if lab in edge:
            continue
        comp = (labels == lab)
        area = int(stats[lab, cv2.CC_STAT_AREA])
        if 20 <= area <= W * H * 0.03 and float(darkgrid[comp].mean()) >= 0.10:
            bg[comp] = 255

    # 3) 形态学填缝 + 羽化
    bg = cv2.morphologyEx(bg, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    alpha = cv2.GaussianBlur(255 - bg, (0, 0), 0.65).astype(np.uint8)

    out = im.copy()
    out.putalpha(Image.fromarray(alpha, "L"))
    name = os.path.basename(path)
    out.save(os.path.join(OUT, name))
    print(f"{name:<24} removed={(alpha<128).mean()*100:5.1f}%")


for p in sorted(glob.glob(os.path.join(SRC, "*.png"))):
    process(p)
