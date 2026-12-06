# tools 说明

## pack_single_file.py（可直接运行）

把 `prototype/m0-dev.html` + `assets/` 里的 11 张 PNG 压成 WebP（最长边 1200、质量 84）后 base64 内嵌，输出根目录 `index.html`。路径自动以脚本所在目录为根，无需修改：

```sh
python tools/pack_single_file.py
```

只有改了开发版功能或素材后才需要重跑。生成的 `index.html` 完全自包含，`file://` 双击可用。

## 其余脚本（处理过程留档）

| 脚本 | 作用 | 输入 → 输出 |
|---|---|---|
| `remove_checker_v8.py` | 棋盘格背景抠图，最终采用算法 | 原始 9 张 PNG → `assets_clean_v8/` |
| `rectify_assets.py` | 迎宾牌透视拉正 + 蛋糕拆 3 并摆正 | `assets_clean_v8/` → `assets/` |
| `reshape_table.py` | 白色桌子右下角布重塑 | 原地改 `assets/白色桌子_*.png` |

这些是当时的处理脚本原样留档，路径常量指向原工作区 `F:\工作之后\5-AI产品经理\订婚拼贴_M0\`，复跑前需改成实际路径。注意 `reshape_table.py` 是原地修改，重复运行会叠加形变。

迭代中尝试过但弃用的方法（相位极性、像素级交替差、GrabCut、窗口周期检测）未放入归档；它们会误删猫毛、桌布褶皱等细纹理，或大面积残留网格。v8 的「低饱和 + 中性色」判据是当前唯一通过全 9 张视觉验收的方案。
