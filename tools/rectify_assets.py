# -*- coding: utf-8 -*-
"""迎宾牌透视矫正为正面 + 蛋糕三拆分并矫正摆放角度。"""
import os
import numpy as np, cv2
from PIL import Image

D = r"F:\工作之后\5-AI产品经理\订婚拼贴_M0"
SRC = D + r"\assets_final"
OUT = D + r"\assets_v4"
os.makedirs(OUT, exist_ok=True)

# ============ 1) 迎宾牌：透视拉正 ============
def rectify_sign():
    p = SRC + r"\迎宾牌_宫崎骏透明底.png"
    a = np.asarray(Image.open(p).convert('RGBA'))
    src = np.float32([[98,133],[796,175],[852,1207],[112,1298]])  # TL TR BR BL
    pw, ph = 740, 1098
    pad = 90
    dst = np.float32([[pad,pad],[pad+pw,pad],[pad+pw,pad+ph],[pad,pad+ph]])
    M = cv2.getPerspectiveTransform(src, dst)
    W, H = pw+2*pad, ph+2*pad
    out = cv2.warpPerspective(a, M, (W,H), flags=cv2.INTER_CUBIC,
                              borderMode=cv2.BORDER_CONSTANT, borderValue=(0,0,0,0))
    Image.fromarray(out).save(OUT + r"\迎宾牌_宫崎骏透明底.png")
    print("迎宾牌 rectified:", out.shape)

# ============ 2) 蛋糕：三连通域拆分 + 旋转校正 ============
def split_cakes():
    p = SRC + r"\订婚蛋糕_宫崎骏透明底.png"
    a = np.asarray(Image.open(p).convert('RGBA'))
    al = a[:,:,3]
    m = cv2.morphologyEx((al>128).astype(np.uint8)*255, cv2.MORPH_CLOSE, np.ones((5,5),np.uint8))
    n,lab,st,_ = cv2.connectedComponentsWithStats(m,8)
    comps=[]
    for i in range(1,n):
        if int(st[i,cv2.CC_STAT_AREA])>2000:
            comps.append((int(st[i,cv2.CC_STAT_AREA]),i,tuple(st[i,:4])))
    comps.sort(reverse=True)
    # comps: [中间主食蛋糕, 右下蛋糕卷, 左下小蛋糕]  按面积
    # 按 y 排序重组：上方=蛋糕1(主食)，下方按 x 分左=蛋糕2 右=蛋糕3
    info=[]
    for area,i,(x,y,w,h) in comps:
        info.append({'area':area,'mask':(lab==i),'x':x,'y':y,'w':w,'h':h})
    top = max(info, key=lambda z: z['y']+z['h'] < 800)  # y小的上方
    top = min(info, key=lambda z: z['y'])
    bottom = [z for z in info if z is not top]
    bottom.sort(key=lambda z:z['x'])
    ordered = [top, bottom[0], bottom[1]]  # 蛋糕1=上, 蛋糕2=左下, 蛋糕3=右下

    for k,z in enumerate(ordered,1):
        mask=(z['mask'].astype(np.uint8)*255)
        ys,xs=np.where(mask>0)
        x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max()
        pad=20
        crop=a[max(0,y0-pad):y1+pad+1, max(0,x0-pad):x1+pad+1].copy()
        cm=mask[max(0,y0-pad):y1+pad+1, max(0,x0-pad):x1+pad+1]
        crop[:,:,3]=np.where(cm>0,crop[:,:,3],0).astype(np.uint8)
        # 旋转校正：用主体轮廓最小外接矩形角度
        cnts,_=cv2.findContours(cm,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
        c=max(cnts,key=cv2.contourArea)
        rect=cv2.minAreaRect(c)
        ang=rect[2]
        # 只做小角度校正（|ang|<20），避免把圆蛋糕转歪
        if ang < -45: ang += 90
        if ang > 45: ang -= 90
        if abs(ang)>1.5 and abs(ang)<20:
            h,w=crop.shape[:2]
            Mc=cv2.getRotationMatrix2D((w/2,h/2), ang*0.6, 1.0)
            crop=cv2.warpAffine(crop,Mc,(w,h),flags=cv2.INTER_CUBIC,
                                borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
        Image.fromarray(crop).save(OUT + f"\\蛋糕{k}_宫崎骏透明底.png")
        print(f"蛋糕{k}: bbox=({x0},{y0},{x1},{y1}) size={crop.shape[1]}x{crop.shape[0]} rot={ang:.1f}")

rectify_sign()
split_cakes()
