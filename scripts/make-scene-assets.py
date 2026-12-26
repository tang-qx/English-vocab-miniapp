"""从用户上传的参考原图重建双主题场景底图与圆形封面（可复现，整屏连续、无拼接痕迹）。

  IMG_20261225_005956.png  -> src/static/isle-icon.jpg（圆形冰山封面）
  IMG_20261225_003009.png  -> src/static/bg-light.jpg（浅色：淡蓝白天空 + 柔和清楚的水波 + 远山冰山层次）
  IMG_20261225_182740.png  -> src/static/bg-dark.jpg（深色：深夜灰蓝夜湖 + 冰山 + 水波，整屏连续无竖框）

原则：
- 不再"原地擦除后张贴补丁"：深色先抹掉参考图里的展示窗框架/顶栏/标题/玻璃卡/按钮/进度条，
  用轮廓续接 + 冰体色带 + 真实水纹镜像延展重建被遮挡区域；再以低频调和场（Laplace 膜）
  把窗内外的色阶平滑衔接，并在旧窗框处做镜像交叉淡化，消除一切竖向/矩形接缝。
- 深色最后一步整片重建连续夜空（按原图干净天空列实测纵向色阶 + 极低幅柔光/起伏/稀疏星点），
  下边界沿冰山脊线收口、其余沿远湖地平线收口，彻底去掉原图深夜球幕/窗影残留，做到整屏一片夜色。
- 浅色按"行基色（纵向平滑）+ 真实水波高频残差镜像延展 + 调色"重建，水面整条统一重建避免块状补丁，
  再叠加低对比远山冰山层次；整体压回过曝的漂白感，保持淡蓝白与低饱和。
- 输出 JPG 控制在 150~350KB 区间，主包远小于 2MB。
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

BASE = Path(__file__).resolve().parent.parent
SRC = Path('C:/Users/tqx20/Downloads')
STATIC = BASE / 'src/static'
PREVIEW = BASE / '.preview'

# 原图优先取 Downloads，找不到时回退到 docs 归档参考图
LIGHT_CANDIDATES = [SRC / 'IMG_20261225_003009.png', BASE / 'docs/ui-references/ref2.png']
DARK_CANDIDATES = [SRC / 'IMG_20261225_182740.png', SRC / 'IMG_20261225_003016.png']
ICON_CANDIDATES = [SRC / 'IMG_20261225_005956.png', SRC / 'IMG_20261225_200846.png',
                   BASE / 'docs/ui-references/ref1.png']


def pick(cands):
    for p in cands:
        if p.exists():
            return p
    raise FileNotFoundError(cands[0])


def load_bgr(path):
    return cv2.imread(str(path), cv2.IMREAD_COLOR)


def smoothstep(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def gblur(a, sx, sy=None):
    return cv2.GaussianBlur(a, (0, 0), sigmaX=float(sx), sigmaY=float(sx if sy is None else sy))


def norm_blur(a, mask, sx, sy=None):
    m = mask.astype(np.float32)
    num = gblur(a * m[..., None], sx, sy)
    den = gblur(m, sx, sy)[..., None] + 1e-6
    return num / den


def feather_rect(h, w, x0, y0, x1, y1, feather):
    yy = np.arange(h, dtype=np.float32)[:, None] + 0.5
    xx = np.arange(w, dtype=np.float32)[None, :] + 0.5
    dx = np.minimum(xx - x0, x1 - xx)
    dy = np.minimum(yy - y0, y1 - yy)
    d = np.minimum(dx, dy)
    return smoothstep((d + feather) / feather)


def feather_circle(h, w, cx, cy, r, feather):
    yy = np.arange(h, dtype=np.float32)[:, None] + 0.5
    xx = np.arange(w, dtype=np.float32)[None, :] + 0.5
    d = r - np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    return smoothstep((d + feather) / feather)


def top_bright(g, x, y0, y1, thr):
    idx = np.where(g[y0:y1, x] > thr)[0]
    return y0 + int(idx[0]) if len(idx) else np.nan


def smooth_series(v, k=5):
    v = np.asarray(v, dtype=np.float32).copy()
    n = len(v)
    out = v.copy()
    for i in range(n):
        seg = v[max(0, i - k):min(n, i + k + 1)]
        seg = seg[~np.isnan(seg)]
        out[i] = seg.mean() if len(seg) else np.nan
    return out


def build_mirror_row(a, y, X0, X1, segs, cross=36):
    """在指定行用若干干净条带交替镜像拼接出宽度 (X1-X0) 的纹理，连接处交叉淡化。"""
    want = (X1 - X0) + cross * 2
    need = (X1 - X0) + cross * 4
    parts, total, i = [], 0, 0
    while total < need or total - cross * max(0, len(parts) - 1) < want:
        s0, s1 = segs[i % len(segs)]
        seg = a[y, s0:s1].astype(np.float32)
        if (i // len(segs)) % 2 == 1:
            seg = seg[::-1]
        parts.append(seg)
        total += len(seg)
        i += 1
    row = parts[0].copy()
    for seg in parts[1:]:
        c = min(cross, len(seg), len(row))
        w = np.linspace(0.0, 1.0, c, dtype=np.float32)[:, None]
        ov = row[-c:] * (1 - w) + seg[:c] * w
        row = np.concatenate([row[:-c], ov, seg[c:]])
    return row[:(X1 - X0)]


def row_tile_fill(a, x0, x1, y0, y1, segs, feather=16, cross=36, feather_y=None):
    """按行用干净条带镜像平铺重建 [x0,x1]×[y0,y1]，逐行对齐两侧边界亮度，四边羽化。"""
    h, w = a.shape[:2]
    fy = feather if feather_y is None else feather_y
    X0, X1 = max(0, int(x0 - feather)), min(w, int(x1 + feather))
    Y0, Y1 = max(0, int(y0 - fy)), min(h, int(y1 + fy))
    xs = np.arange(X0, X1, dtype=np.float32)
    ys = np.arange(Y0, Y1, dtype=np.float32)
    ax = smoothstep(1.0 - np.maximum(np.maximum(x0 - xs, xs - x1), 0.0) / max(1.0, feather))[:, None]
    ay = smoothstep(1.0 - np.maximum(np.maximum(y0 - ys, ys - y1), 0.0) / max(1.0, fy))[:, None]
    res = a.copy()
    for j, y in enumerate(range(Y0, Y1)):
        if ay[j, 0] <= 0.0:
            continue
        rr = build_mirror_row(a, y, X0, X1, segs, cross)
        bl = a[y, max(0, int(x0 - 28)):int(x0)].mean(axis=0)
        br = a[y, int(x1):min(w, int(x1 + 28))].mean(axis=0)
        dl = bl - rr[:28].mean(axis=0)
        dr = br - rr[-28:].mean(axis=0)
        t = np.linspace(0.0, 1.0, X1 - X0, dtype=np.float32)[:, None]
        rr = rr + dl * (1 - t) + dr * t
        alpha = ax * ay[j, 0]
        res[y, X0:X1] = a[y, X0:X1] * (1 - alpha) + rr * alpha
    a[:] = res


def row_interp_fill(a, x0, x1, y0, y1, feather=16, band=24):
    """按行在两侧干净边界带之间做线性衔接（适合平滑天空/雾气），并沿纵向微平滑。"""
    h, w = a.shape[:2]
    X0, X1 = max(0, int(x0 - feather)), min(w, int(x1 + feather))
    Y0, Y1 = max(0, int(y0)), min(h, int(y1))
    L = np.zeros((Y1 - Y0, 3), np.float32)
    R = np.zeros((Y1 - Y0, 3), np.float32)
    for j, y in enumerate(range(Y0, Y1)):
        L[j] = a[y, max(0, int(x0 - band)):int(x0)].mean(axis=0)
        R[j] = a[y, int(x1):min(w, int(x1 + band))].mean(axis=0)
    if Y1 - Y0 > 4:
        L = gblur(L[:, None, :], 0.6, 2.4).reshape(-1, 3)
        R = gblur(R[:, None, :], 0.6, 2.4).reshape(-1, 3)
    xs = np.arange(X0, X1, dtype=np.float32)
    ax = smoothstep(1.0 - np.maximum(np.maximum(x0 - xs, xs - x1), 0.0) / feather)[:, None]
    t = np.clip((xs - x0) / max(1.0, (x1 - x0)), 0.0, 1.0)[:, None]
    res = a.copy()
    for j, y in enumerate(range(Y0, Y1)):
        fill = L[j] * (1 - t) + R[j] * t
        res[y, X0:X1] = a[y, X0:X1] * (1 - ax) + fill * ax
    a[:] = res


def save_jpg(a, path, max_width=1920, lo_kb=150, hi_kb=350, prefer_q=92):
    """保存 JPG 并把体积控制在 [lo_kb, hi_kb] 区间（优先质量高且不超上限）。"""
    h, w = a.shape[:2]
    if w > max_width:
        scale = max_width / w
        a = cv2.resize(a, (max_width, int(round(h * scale))), interpolation=cv2.INTER_AREA)
    rgb = cv2.cvtColor(np.clip(a, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)
    im = Image.fromarray(rgb)
    best = None
    for q in [prefer_q, 90, 88, 86, 94, 96, 97, 98, 84, 80]:
        from io import BytesIO
        buf = BytesIO()
        im.save(buf, 'JPEG', quality=q, optimize=True, progressive=True)
        kb = len(buf.getvalue()) / 1024.0
        if lo_kb <= kb <= hi_kb:
            best = (q, kb, buf.getvalue())
            break
        if kb <= hi_kb and (best is None or not (lo_kb <= best[1] <= hi_kb)):
            if best is None or kb > best[1]:
                best = (q, kb, buf.getvalue())
    q, kb, data = best
    path.write_bytes(data)
    print('saved', path.name, a.shape[1], 'x', a.shape[0], f'q={q}', f'{kb:.1f} KB')


# =====================================================================
# 浅色：淡蓝白天空 + 柔和但清楚的水波 + 低对比远山冰山层次
# =====================================================================
def add_soft_iceberg(img, cx, y_base, width, height, seed=1, strength=0.9, flip=1, haze=0.0):
    """在湖面上叠加低对比的柔和远山冰山（淡蓝白，无硬描边），带淡淡倒影。"""
    h, w = img.shape[:2]
    rng = np.random.default_rng(seed)
    half = int(width * 0.62)
    x0, x1 = max(0, int(cx) - half), min(w, int(cx) + half)
    xs = np.arange(x0, x1, dtype=np.float32)
    u = (xs - cx) / (width * 0.5) * flip
    hgt = np.zeros_like(u)
    peaks = [
        (rng.uniform(-0.42, -0.12), rng.uniform(0.50, 0.78), rng.uniform(0.12, 0.2)),
        (rng.uniform(-0.12, 0.20), 1.0, rng.uniform(0.13, 0.2)),
        (rng.uniform(0.22, 0.46), rng.uniform(0.48, 0.76), rng.uniform(0.11, 0.18)),
    ]
    for c, amp, sig in peaks:
        hgt = np.maximum(hgt, amp * np.exp(-((u - c) ** 2) / (2 * sig * sig)))
    hgt = np.minimum(hgt, 1.0) * np.clip(1.0 - np.abs(u) ** 2.6, 0, 1) ** 0.6
    # 轮廓起伏（轻微山脊）
    ridge = 1.0 + 0.05 * np.sin(u * 9.0 + rng.uniform(0, 6.28)) * np.clip(np.abs(u), 0, 1)
    tops = y_base - height * hgt * ridge
    fade_x = np.clip((1.0 - np.abs(u) / 1.02) / 0.10, 0, 1)

    top_col = np.array([255, 250, 245], np.float32)   # BGR：近白的淡蓝
    mid_col = np.array([252, 239, 226], np.float32)
    base_col = np.array([245, 222, 201], np.float32)

    for j, x in enumerate(range(x0, x1)):
        if hgt[j] < 0.02:
            continue
        top = tops[j]
        yb = int(round(y_base))
        ys = np.arange(max(0, int(top) - 3), yb, dtype=np.float32)
        if len(ys) == 0:
            continue
        t = np.clip((ys - top) / max(1.0, y_base - top), 0.0, 1.0)
        # 竖向渐变：顶部近白 → 中部淡蓝 → 底部雾蓝；右侧略暗形成体块
        shade = 0.92 + 0.08 * np.cos((u[j] * 1.2 + 0.4) * 2.0)
        col = np.where(t[:, None] < 0.55,
                       top_col * (1 - t[:, None] / 0.55) + mid_col * (t[:, None] / 0.55),
                       mid_col * (1 - (t[:, None] - 0.55) / 0.45) + base_col * ((t[:, None] - 0.55) / 0.45))
        col = col * (shade if shade <= 1 else 1.0) + (col - col) * 0.0
        # 抗锯齿顶部边缘
        aa = smoothstep((ys - top) / 2.6)
        # 山脚向水面雾气融化，避免"纸片剪影"的硬底边
        melt = 1.0 - 0.55 * smoothstep((ys - (y_base - height * 0.35)) / max(1.0, height * 0.35))
        alpha = aa * melt * fade_x[j] * strength
        alpha = alpha[:, None]
        yi = ys.astype(int)
        img[yi, x] = img[yi, x] * (1 - alpha) + col * alpha
        # 柔和水面倒影
        ry0 = yb
        ry1 = min(h, yb + int(height * 0.85))
        if ry1 > ry0:
            rys = np.arange(ry0, ry1, dtype=np.float32)
            rt = (rys - ry0) / max(1.0, float(ry1 - ry0))
            ra = (1 - rt) ** 1.8 * strength * 0.34 * fade_x[j]
            ra = ra[:, None]
            rcol = base_col[None, :] * 0.55 + np.array([255, 250, 246], np.float32)[None, :] * 0.45
            img[rys.astype(int) + 0, x] = img[rys.astype(int), x] * (1 - ra) + rcol * ra


def make_light():
    src = load_bgr(pick(LIGHT_CANDIDATES)).astype(np.float32)
    h, w = src.shape[:2]

    # ---------- 1. 行基色（干净侧带均值 + 纵向平滑），保留参考图的天空/水面过渡 ----------
    clean_cols = np.r_[30:480, 1568:2018]
    base = src[:, clean_cols].mean(axis=1)                                 # (h,3)
    base = gblur(base[:, None, :], 0.8, 22).reshape(h, 3)
    resid = src - base[:, None, :]

    Y_HORIZON = 752
    # 目标基色（略压回过曝、偏淡蓝，避免强渐变与高饱和）
    ky = np.array([0, 220, 480, 640, 744, 772, 830, 930, 1010, 1088], np.float32)
    kr = np.array([204, 209, 219, 227, 236, 232, 222, 203, 192, 180], np.float32)
    kg = np.array([222, 226, 234, 240, 245, 243, 236, 222, 215, 206], np.float32)
    kb = np.array([246, 248, 251, 253, 253, 253, 251, 247, 243, 238], np.float32)
    ty = np.arange(h, dtype=np.float32)
    tgt = np.stack([np.interp(ty, ky, kb), np.interp(ty, ky, kg), np.interp(ty, ky, kr)], axis=1)  # BGR
    tgt = gblur(tgt[:, None, :], 0.8, 18).reshape(h, 3)

    gain = np.interp(ty, [0, 700, 760, 860, 1000, 1088], [0.85, 0.85, 1.05, 1.55, 2.0, 2.25]).astype(np.float32)
    gvec = np.stack([gain * 1.00, gain * 0.96, gain * 0.88], axis=1)       # BGR：波峰更白、波谷更蓝
    graded = tgt[:, None, :] + resid * gvec[:, None, :]

    # ---------- 2. 遮罩：圆形徽标 / 标题 / 卡片 / 按钮（含柔光与投影） ----------
    def M():
        return np.zeros((h, w), np.float32)
    m_emb = feather_circle(h, w, 1027, 193, 122, 22) * 0.0  # 占位，下面用并集
    m_emb = feather_circle(h, w, 1027, 193, 126, 30)
    m_title = feather_rect(h, w, 652, 320, 1398, 464, 34)
    m_card = feather_rect(h, w, 548, 492, 1502, 876, 40)
    m_btn = feather_rect(h, w, 786, 890, 1256, 1046, 40)
    mask = np.clip(np.maximum.reduce([m_emb, m_title, m_card, m_btn]), 0, 1)

    # ---------- 3. 遮罩区填充：目标基色 + 同源水波残差镜像延展 ----------
    fill = np.repeat(tgt[:, None, :], w, axis=1).astype(np.float32)
    segs = [(60, 286), (428, 520), (1540, 1756), (1904, 1992)]   # 避开气泡的干净水波条带
    segs2 = [(120, 360), (500, 620), (1620, 1880)]               # 第二组相位，打散镜像周期
    clip_lim = 58.0
    for y in range(Y_HORIZON - 60, h):
        tile1 = build_mirror_row(resid, y, 0, w, segs, cross=56)
        tile2 = build_mirror_row(resid, y, 0, w, segs2, cross=72)
        tile = np.clip(tile1 * 0.65 + tile2 * 0.35, -clip_lim, clip_lim)
        tile = tile - tile.mean(axis=0, keepdims=True)
        fill[y] = tgt[y][None, :] + tile * gvec[y][None, :]
    # 水面纵向轻柔化，消除规则条纹与水平亮带
    fill[Y_HORIZON - 60:] = gblur(fill[Y_HORIZON - 60:], 1.4, 2.6)
    out = graded * (1 - mask[..., None]) + fill * mask[..., None]
    # 水面按 110px 平滑过渡，不再在 Y_HORIZON 处硬切；UI 遮罩区始终用重建结果
    yy_w = np.arange(h, dtype=np.float32)[:, None, None]
    w_water = np.maximum(mask[..., None], smoothstep((yy_w - (Y_HORIZON - 55)) / 110.0))
    out = out * (1 - w_water) + fill * w_water

    # ---------- 4. 远山冰山层次（低对比、柔和，左右远山 + 湖心小远山） ----------
    add_soft_iceberg(out, cx=300, y_base=766, width=430, height=96, seed=11, strength=0.86, flip=1)
    add_soft_iceberg(out, cx=1768, y_base=762, width=400, height=86, seed=23, strength=0.84, flip=-1)
    add_soft_iceberg(out, cx=1128, y_base=760, width=170, height=40, seed=37, strength=0.72, flip=1)
    add_soft_iceberg(out, cx=742, y_base=762, width=120, height=28, seed=41, strength=0.62, flip=-1)

    save_jpg(out, STATIC / 'bg-light.jpg', prefer_q=92)
    Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)).resize(
        (1000, int(round(h * 1000 / w))), Image.LANCZOS).save(PREVIEW / 'dbg-light.png')


# =====================================================================
# 深色：整屏连续深夜灰蓝夜湖 + 冰山 + 水波（无窗框、无矩形色块）
# =====================================================================
def make_dark():
    src = load_bgr(pick(DARK_CANDIDATES)).astype(np.float32)
    h, w = src.shape[:2]
    # —— 182740 版几何（2048x1028）——
    WX0, WX1, WY0, WY1 = 437, 1622, 175, 1009          # 旧展示窗边框线中点
    Y_BASE = 720.0                                       # 冰山入水线
    Y_H = 716.0                                          # 分带用水线

    a = src.copy()
    g = a.mean(axis=2)

    # 旧窗外的暗边投影带与窗框细线统一在 2f 步骤 inpaint 修复

    # ---------- 2. 清空内景 UI（顶栏先以顶栏下方干净夜空占位，最后再续接冰峰） ----------
    a[174:253, WX0 + 2:WX1 - 1] = a[252:253, WX0 + 2:WX1 - 1]
    g = a.mean(axis=2)

    # 2a) 标题文字：只修字形笔画区域（掩膜 inpaint），保留背后雾穹明暗
    tm = ((g[300:425, 650:1420] > 88) & (g[300:425, 650:1420] < 256)).astype(np.uint8)
    tm = cv2.dilate(tm, np.ones((7, 7), np.uint8), iterations=1)
    tmask = np.zeros((h, w), np.uint8)
    tmask[300:425, 650:1420] = tm
    if tmask.any():
        a8 = cv2.inpaint(np.clip(a, 0, 255).astype(np.uint8), tmask, 5, cv2.INPAINT_TELEA)
        a = a8.astype(np.float32)
        g = a.mean(axis=2)

    # 2b) 玻璃卡：轮廓续接 + 真实翼面纹理按相对深度续接 + 水线倒影重建
    THR = 165

    def clean_series(v):
        v = np.asarray(v, dtype=np.float32).copy()
        med = np.full(len(v), np.nan, np.float32)
        for i in range(len(v)):
            seg = v[max(0, i - 3):min(len(v), i + 4)]
            seg = seg[~np.isnan(seg)]
            if len(seg):
                med[i] = np.median(seg)
        bad = np.abs(v - med) > 10
        v[bad] = np.nan
        return v

    lx = np.arange(600, 796, 2); ly = clean_series(np.array([top_bright(g, x, 540, 760, THR) for x in lx], np.float32))
    rx = np.arange(1272, 1468, 2); ry = clean_series(np.array([top_bright(g, x, 540, 760, THR) for x in rx], np.float32))
    txs = np.arange(902, 1206, 2); tys = clean_series(np.array([top_bright(g, x, 360, 487, THR) for x in txs], np.float32))

    XR0, XR1 = 560, 1560
    ridge = np.full(XR1 - XR0, np.nan, np.float32)
    for arr_x, arr_y in ((lx, ly), (rx, ry), (txs, tys)):
        m = ~np.isnan(arr_y)
        ridge[arr_x[m] - XR0] = arr_y[m]
    idx = np.arange(XR0, XR1)
    known = ~np.isnan(ridge)
    ridge_lin = np.interp(idx, idx[known], ridge[known]).astype(np.float32)
    for _ in range(2):
        ridge_lin = gblur(ridge_lin[None, :, None], 2.2, 1).ravel()

    def slope_at(xq):
        w0 = np.where(known & (np.abs(idx - xq) <= 30))[0]
        if len(w0) < 6:
            return 0.0
        return float(np.polyfit(idx[w0], ridge[w0], 1)[0])

    ridge2 = ridge.copy()
    gap = np.where(~known)[0]
    for seg in np.split(gap, np.where(np.diff(gap) > 1)[0] + 1):
        if len(seg) == 0:
            continue
        i0 = max(0, seg[0] - 1); i1 = min(len(ridge) - 1, seg[-1] + 1)
        xa, xb = float(idx[i0]), float(idx[i1])
        ya, yb = float(ridge_lin[i0]), float(ridge_lin[i1])
        sa, sb = slope_at(xa), slope_at(xb)
        L = max(1.0, xb - xa)
        tt = (idx[seg] - xa) / L
        ridge2[seg] = ((2 * tt ** 3 - 3 * tt ** 2 + 1) * ya + (tt ** 3 - 2 * tt ** 2 + tt) * L * sa +
                       (-2 * tt ** 3 + 3 * tt ** 2) * yb + (tt ** 3 - tt ** 2) * L * sb)
    ridge_full = np.where(np.isnan(ridge2), ridge_lin, ridge2).astype(np.float32)
    # 形态学开运算压掉窄而深的 V 形缺口（原图卡片顶部缝隙被误检成脊线凹口）
    rf1 = ridge_full[None, :]
    rf1 = cv2.morphologyEx(rf1.astype(np.float32), cv2.MORPH_OPEN, np.ones((1, 97), np.uint8))
    ridge_full = np.minimum(ridge_full, rf1[0])  # 取更小 y（更高）以抹平窄缺口
    ridge_full = gblur(ridge_full[None, :, None], 2.2, 1).ravel()
    ridge_full = np.clip(ridge_full, 360, 760)

    def ridge_at(x):
        return float(np.interp(x, idx, ridge_full))

    BX0, BX1, BY0, BY1 = 754, 1312, 444, 824
    bxs = np.arange(BX0, BX1, dtype=np.float32)
    bys = np.arange(BY0, BY1, dtype=np.float32)
    rvals = np.array([ridge_at(x) for x in bxs], np.float32)

    # 天空段：远离卡片柔光的干净侧带逐行衔接
    Lband = a[:, 560:648].mean(axis=1)
    Rband = a[:, 1372:1412].mean(axis=1)
    validL = bys < (ridge_at(604) - 12)
    validR = bys < (ridge_at(1392) - 12)
    Ls = Lband[BY0:BY1].copy(); Rs = Rband[BY0:BY1].copy()
    for arr, valid in ((Ls, validL), (Rs, validR)):
        last = arr[0]
        for jj in range(len(arr)):
            if valid[jj]:
                last = arr[jj]
            else:
                arr[jj] = last
    Ls = gblur(Ls[:, None, :], 0.8, 3.0).reshape(-1, 3)
    Rs = gblur(Rs[:, None, :], 0.8, 3.0).reshape(-1, 3)
    txb = np.clip((bxs - BX0) / (BX1 - BX0), 0, 1)[None, :, None]
    sky_fill = Ls[:, None, :] * (1 - txb) + Rs[:, None, :] * txb

    # 冰体段：左右翼低频色带（亮面/暗面）按深度与横向平滑过渡 + 真实翼面高频切面细节
    def flank_profile(x0, x1, rf):
        prof = np.zeros((16, 3), np.float32)
        cnt = np.zeros(16, np.float32)
        for x in range(x0, x1):
            yr = rf(x)
            for y in range(int(yr) + 2, int(Y_BASE) - 2):
                t = (y - yr) / max(1.0, Y_BASE - yr)
                b = min(15, int(t * 15.999))
                prof[b] += a[y, x]; cnt[b] += 1
        prof /= np.maximum(cnt, 1)[:, None]
        for b in range(1, 16):
            if cnt[b] < 5:
                prof[b] = prof[b - 1]
        return prof

    def ridge_l(x):
        v = np.where(np.isnan(ly), np.nanmedian(ly), ly)
        return float(np.interp(x, lx, v))

    def ridge_r(x):
        v = np.where(np.isnan(ry), np.nanmedian(ry), ry)
        return float(np.interp(x, rx, v))

    PL = flank_profile(690, 752, ridge_l)     # 左翼亮面
    PR = flank_profile(1320, 1404, ridge_r)   # 右翼背光面

    def sample_prof(prof, t):
        idxf = np.clip(t, 0.0, 1.0) * 15.999
        i0 = np.floor(idxf).astype(int); i1 = np.minimum(i0 + 1, 15)
        f = (idxf - i0)[..., None]
        return prof[i0] * (1 - f) + prof[i1] * f

    T = (bys[:, None] - rvals[None, :]) / np.maximum(Y_BASE - rvals[None, :], 1.0)
    Tc = np.clip(T, 0.0, 1.0)
    uface = smoothstep(np.clip((bxs - 1020.0) / 150.0, 0.0, 1.0))[None, :, None]
    base_body = sample_prof(PL, Tc) * (1 - uface) + sample_prof(PR, Tc) * uface

    hf = a - gblur(a, 7.0)

    def side_detail(x_list, s0, s1, from_left):
        per = s1 - s0
        period = 2 * per
        out = np.empty((len(bys), len(x_list), 3), np.float32)
        for ii, x in enumerate(x_list):
            if from_left:
                off = (x - BX0) % period
                sx = (s1 - 1 - off) if off < per else (s0 + (off - per))
            else:
                off = (BX1 - 1 - x) % period
                sx = (s0 + off) if off < per else (s1 - 1 - (off - per))
            sx = int(np.clip(sx, s0, s1 - 1))
            yr_s = ridge_at(sx)
            yr_t = ridge_at(x)
            tt = np.clip((bys - yr_t) / max(1.0, Y_BASE - yr_t), 0.0, 1.0)
            ysrc = np.clip(yr_s + tt * (Y_BASE - 8.0 - yr_s), 0, h - 1.001)
            y0i = np.floor(ysrc).astype(int)
            f = (ysrc - y0i)[:, None]
            out[:, ii] = hf[y0i, sx] * (1 - f) + hf[np.minimum(y0i + 1, h - 1), sx] * f
        return out

    mid = (BX0 + BX1) // 2
    OV = 34
    left_cols = np.arange(BX0, mid + OV, dtype=np.float32)
    right_cols = np.arange(mid - OV, BX1, dtype=np.float32)
    DL = side_detail(left_cols, 604, 752, True)
    DR = side_detail(right_cols, 1316, 1464, False)
    detail = np.empty_like(base_body)
    cL_end = mid + OV - BX0
    cR_start = mid - OV - BX0
    detail[:, :cR_start] = DL[:, :cR_start]
    detail[:, cL_end:] = DR[:, cL_end - cR_start:]
    blendw = smoothstep(np.linspace(0, 1, 2 * OV, dtype=np.float32))[None, :, None]
    detail[:, cR_start:cL_end] = DL[:, cR_start:cL_end] * (1 - blendw) + DR[:, :2 * OV] * blendw
    detail = np.clip(detail, -18.0, 18.0)
    body = base_body + detail * 0.55
    rim = np.exp(-np.clip(bys[:, None] - rvals[None, :], 0, None) / 10.0)[..., None]
    body = body + rim * np.array([16, 18, 20], np.float32)

    # 水线段（y>Y_H）：用卡片两侧干净同排水纹镜像平铺，并逐行对齐两侧真实倒影亮度
    segs_strip = [(540, 742), (1330, 1470)]
    water = np.zeros_like(body)
    tlin = np.linspace(0.0, 1.0, BX1 - BX0, dtype=np.float32)[:, None]
    for jj, y in enumerate(bys):
        if y > Y_H:
            sy_src = int(min(h - 1, 814 + (y - Y_H) * 0.45))
            rr = build_mirror_row(a, sy_src, BX0, BX1, segs_strip, 40)
            bl = a[int(y), BX0 - 28:BX0].mean(axis=0)
            br = a[int(y), BX1:BX1 + 28].mean(axis=0)
            rr = rr + (bl - rr[:28].mean(axis=0)) * (1 - tlin) + (br - rr[-28:].mean(axis=0)) * tlin
            water[jj] = rr

    is_sky = (bys[:, None] < rvals[None, :])[..., None]
    is_body = ((bys[:, None] >= rvals[None, :]) & (bys[:, None] <= Y_H))[..., None]
    fill = np.where(is_sky, sky_fill, np.where(is_body, body, water))

    m_card = feather_rect(h, w, 778, 468, 1288, 800, 22)
    region = m_card[BY0:BY1, BX0:BX1][..., None]
    a[BY0:BY1, BX0:BX1] = a[BY0:BY1, BX0:BX1] * (1 - region) + fill * region
    g = a.mean(axis=2)

    # 2d) 开始学习按钮（含柔光）：按行镜像水纹重建
    row_tile_fill(a, 872, 1184, 810, 916, segs=[(620, 850), (1210, 1420)], feather=20, feather_y=18)

    # 2d2) 右侧竖向进度条（含辉光/投影）：该带位于地平线雾光区，逐行取右侧干净背景色带
    #      （x 1592..1618，避开左侧冰山尾翼与右侧旧窗框）横向铺平，四边羽化融入
    bx0, bx1, by0, by1 = 1452, 1594, 440, 902
    prof_bar = a[by0:by1, 1690:1738].mean(axis=1)                     # (rows,3) 旧窗外右侧干净天空带
    prof_bar = gblur(prof_bar[:, None, :], 0.8, 6).reshape(-1, 3)
    m_bar = feather_rect(h, w, bx0, by0, bx1, by1, 26)[by0:by1, :, None]
    mxb = smoothstep(1.0 - np.maximum(
        np.maximum(bx0 - np.arange(w, dtype=np.float32), np.arange(w, dtype=np.float32) - bx1), 0) / 26.0)[None, :, None]
    m_bar = m_bar * mxb
    fill_bar = np.repeat(prof_bar[:, None, :], w, axis=1)
    a[by0:by1] = a[by0:by1] * (1 - m_bar) + fill_bar * m_bar

    # 2e) 旧窗框细线修补（圆角矩形路径 inpaint），并镜像修掉窗外底部暗边
    bm = np.zeros((h, w), np.uint8)
    rad = 26
    x0b, y0b, x1b, y1b = WX0 - 1, WY0 - 1, WX1 + 1, WY1 + 1
    cv2.line(bm, (x0b + rad, y0b), (x1b - rad, y0b), 255, 10)
    cv2.line(bm, (x0b + rad, y1b), (x1b - rad, y1b), 255, 12)
    cv2.line(bm, (x0b, y0b + rad), (x0b, y1b - rad), 255, 14)
    cv2.line(bm, (x1b, y0b + rad), (x1b, y1b - rad), 255, 14)
    for cx, cy in ((x0b + rad, y0b + rad), (x1b - rad, y0b + rad), (x0b + rad, y1b - rad), (x1b - rad, y1b - rad)):
        cv2.circle(bm, (cx, cy), rad, 255, 12)
    # 窗外暗边投影带（左 / 右 / 底）：一并由周围真实画面 inpaint 补回
    bm[WY0 - 20:h, 386:439] = 255
    bm[WY0 - 20:h, 1621:1678] = 255
    bm[WY1 + 1:h, 386:1678] = 255
    a8 = cv2.inpaint(np.clip(a, 0, 255).astype(np.uint8), bm, 6, cv2.INPAINT_TELEA)
    a = a8.astype(np.float32)

    # ---------- 3. 低频调和：让内景色阶在旧窗边界与外侧连续，280px 内平滑回归 ----------
    yy = np.arange(h, dtype=np.float32)[:, None] + 0.5
    xx = np.arange(w, dtype=np.float32)[None, :] + 0.5
    FX0, FY0, FX1, FY1 = WX0 + 2, WY0 + 2, WX1 - 2, WY1 - 2
    inside = (xx > FX0) & (xx < FX1) & (yy > FY0) & (yy < FY1)
    LF_in = norm_blur(a, inside, 44)
    LF_out = norm_blur(a, ~inside, 44)
    pad = 10
    Hh = FY1 - FY0; Ww = FX1 - FX0
    top = LF_out[FY0 - pad, FX0:FX1]
    bot = LF_out[min(h - 1, FY1 + pad), FX0:FX1]
    lft = LF_out[FY0:FY1, FX0 - pad]
    rgt = LF_out[FY0:FY1, min(w - 1, FX1 + pad)]
    sc = 4
    Hs, Ws = Hh // sc + 1, Ww // sc + 1
    grid_y = np.linspace(0, Hh - 1, Hs).astype(np.float32)
    grid_x = np.linspace(0, Ww - 1, Ws).astype(np.float32)
    tyy = (grid_y / max(1.0, Hh - 1))[:, None, None]
    txx = (grid_x / max(1.0, Ww - 1))[None, :, None]
    ttop = np.stack([np.interp(grid_x, np.arange(Ww), top[:, c]) for c in range(3)], axis=1)
    tbot = np.stack([np.interp(grid_x, np.arange(Ww), bot[:, c]) for c in range(3)], axis=1)
    tlft = np.stack([np.interp(grid_y, np.arange(Hh), lft[:, c]) for c in range(3)], axis=1)
    trgt = np.stack([np.interp(grid_y, np.arange(Hh), rgt[:, c]) for c in range(3)], axis=1)
    Hf = 0.25 * ((1 - tyy) * ttop[None] + tyy * tbot[None] + (1 - txx) * tlft[:, None] + txx * trgt[:, None])
    Hf[0, :] = ttop; Hf[-1, :] = tbot; Hf[:, 0] = tlft; Hf[:, -1] = trgt
    omega = 1.86
    I, J = np.meshgrid(np.arange(Hs), np.arange(Ws), indexing='ij')
    inner_mask = (I > 0) & (I < Hs - 1) & (J > 0) & (J < Ws - 1)
    red = ((I + J) % 2 == 0) & inner_mask
    blk = ((I + J) % 2 == 1) & inner_mask
    for _ in range(300):
        for mk in (red, blk):
            avg = 0.25 * (np.roll(Hf, 1, 0) + np.roll(Hf, -1, 0) + np.roll(Hf, 1, 1) + np.roll(Hf, -1, 1))
            Hf[mk] = Hf[mk] + omega * (avg[mk] - Hf[mk])
    Hup = cv2.resize(Hf.astype(np.float32), (Ww, Hh), interpolation=cv2.INTER_CUBIC)
    Hall = a.copy()
    Hall[FY0:FY0 + Hh, FX0:FX0 + Ww] = Hup
    d_edge = np.minimum(np.minimum(xx - FX0, FX1 - xx), np.minimum(yy - FY0, FY1 - yy))
    wgt_c = smoothstep(1.0 - np.clip(d_edge / 285.0, 0.0, 1.0))
    corr = (Hall - LF_in) * wgt_c[..., None] * inside[..., None]
    a = a + corr

    # ---------- 4. 旧窗框处纹理镜像交叉淡化（低频已一致，仅融合水纹相位） ----------
    def crossfade_vertical(xb, bw):
        nonlocal a
        xs_ = np.arange(xb - bw, xb + bw + 1)
        w_ = smoothstep((xs_ - (xb - bw)) / (2.0 * bw))[None, :, None]
        L = len(xs_) // 2
        outer = np.empty((h, len(xs_), 3), np.float32)
        inner = np.empty((h, len(xs_), 3), np.float32)
        outer[:, :L + 1] = a[:, xs_[:L + 1]]
        inner[:, :L + 1] = a[:, np.clip(2 * xb - xs_[:L + 1], 0, w - 1)]
        outer[:, L + 1:] = a[:, np.clip(2 * xb - xs_[L + 1:], 0, w - 1)]
        inner[:, L + 1:] = a[:, xs_[L + 1:]]
        a[:, xs_] = outer * (1 - w_) + inner * w_

    def crossfade_horizontal(yb, bw):
        nonlocal a
        ys_ = np.arange(yb - bw, yb + bw + 1)
        w_ = smoothstep((ys_ - (yb - bw)) / (2.0 * bw))[:, None, None]
        L = len(ys_) // 2
        outer = np.empty((len(ys_), w, 3), np.float32)
        inner = np.empty((len(ys_), w, 3), np.float32)
        outer[:L + 1] = a[ys_[:L + 1]]
        inner[:L + 1] = a[np.clip(2 * yb - ys_[:L + 1], 0, h - 1)]
        outer[L + 1:] = a[np.clip(2 * yb - ys_[L + 1:], 0, h - 1)]
        inner[L + 1:] = a[ys_[L + 1:]]
        a[ys_] = outer * (1 - w_) + inner * w_

    crossfade_vertical(FX0, 28)
    crossfade_vertical(FX1, 28)
    crossfade_horizontal(FY1, 18)

    # ---------- 5. 整屏夜空重建 ----------
    # 原图上半部有一块占满画面的深色球幕/旧窗投影残留，若只做局部融合仍会读成"暗色圆顶 + 竖条"。
    # 这里按原图两侧干净天空列测得的纵向色阶（均已换算到原图 2048x1028 坐标），
    # 整片重建连续夜空（夜空→地平线微光→入水暗带），下边界沿冰山脊线收口，其余沿远湖地平线收口，
    # 再叠加极低幅度柔光/低频起伏/稀疏星点。
    nb = np.zeros((h, w), np.uint8)
    sub = a[448:500, 1075:1135].mean(axis=2)
    nb[448:500, 1075:1135] = ((sub < 96).astype(np.uint8)) * 255
    nb = cv2.dilate(nb, np.ones((5, 5), np.uint8))
    if nb.any():
        a = cv2.inpaint(np.clip(a, 0, 255).astype(np.uint8), nb, 6, cv2.INPAINT_TELEA).astype(np.float32)

    sky_y = np.array([0, 213, 384, 469, 555, 597, 640, 661, 683, 704, 717], np.float32)
    sky_c = np.array([                                   # RGB（原图干净天空列实测色阶）
        [46, 62, 87], [46, 61, 88], [48, 65, 93], [50, 68, 96], [56, 84, 113],
        [64, 97, 130], [70, 110, 146], [64, 103, 140], [48, 84, 119], [37, 62, 96], [32, 54, 86],
    ], np.float32)
    ty_ = np.arange(h, dtype=np.float32)
    sky_col = np.stack([np.interp(ty_, sky_y, sky_c[:, c]) for c in range(3)], axis=1)   # (h,3) RGB
    sky = np.repeat(sky_col[:, None, :], w, axis=1)
    gx = ((np.arange(w, dtype=np.float32)[None, :] - 1024.0) / 660.0) ** 2
    gy = ((ty_[:, None] - 624.0) / 213.0) ** 2
    sky += np.exp(-gx - gy)[..., None] * np.array([9.0, 12.0, 15.0], np.float32)
    rng = np.random.default_rng(7)
    lowf = cv2.resize(rng.normal(0, 1, (16, 34)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    lowf = gblur(lowf, 8.5)
    sky += lowf[..., None] * np.array([2.0, 2.2, 2.4], np.float32)
    grain = gblur(rng.normal(0, 1, (h, w)).astype(np.float32), 0.7) * 1.5
    sky += grain[..., None] * np.array([0.90, 0.96, 1.0], np.float32)
    sky = np.clip(sky, 0, 255)
    stars = np.zeros((h, w), np.float32)
    for _ in range(130):
        sx = int(rng.integers(330, 1700)); sy_ = int(rng.integers(8, 580))
        amp = float(rng.uniform(24, 82)); rad = float(rng.uniform(0.7, 1.5))
        rr = int(np.ceil(rad * 3))
        yy0, yy1 = max(0, sy_ - rr), min(h, sy_ + rr + 1)
        xx0, xx1 = max(0, sx - rr), min(w, sx + rr + 1)
        Yg, Xg = np.mgrid[yy0:yy1, xx0:xx1]
        stars[yy0:yy1, xx0:xx1] += amp * np.exp(-(((Xg - sx) ** 2 + (Yg - sy_) ** 2) / (2 * rad * rad)))
    sky_bgr = sky[..., ::-1] + stars[..., None] * np.array([1.0, 0.96, 0.92], np.float32)

    # 天空下边界：主冰山段沿脊线，其余沿远湖地平线 ~Y_H；两端（远山/远冰山）抬到 y≈560 不覆盖
    yb = np.full(w, Y_H, np.float32)
    for x in range(560, 1420):
        yb[x] = ridge_at(x)
    yb = np.clip(yb, 320.0, 716.0)
    # 冰体右翼在 x≈1415 入水，其后直接回落到远湖地平线，避免把"冰脚外侧的雾光带"留在旧着色里
    for x in range(1420, 1466):
        tt = (x - 1420) / 46.0
        yb[x] = yb[1419] * (1 - tt) + Y_H * tt
    xr0, xr1 = 235, 330
    for x in range(0, xr0):
        yb[x] = 560.0
    for x in range(xr0, xr1):
        yb[x] = 560.0 + (Y_H - 560.0) * smoothstep((x - xr0) / float(xr1 - xr0))
    xl0, xl1 = 1770, 1845
    for x in range(xl0, xl1):
        yb[x] = Y_H - (Y_H - 560.0) * smoothstep((x - xl0) / float(xl1 - xl0))
    for x in range(xl1, w):
        yb[x] = 560.0
    kk = np.exp(-0.5 * (np.arange(-48, 49) / 15.0) ** 2).astype(np.float32); kk /= kk.sum()
    yb = np.convolve(np.pad(yb, 48, mode='edge'), kk, mode='valid')
    Yg = np.arange(h, dtype=np.float32)[:, None]
    xs_all = np.arange(w, dtype=np.float32)
    # 冰峰脊线保持清晰羽化，远湖地平线做更宽的薄雾过渡，消除横贯全幅的硬水线
    ice_vfe_mask = smoothstep((xs_all - 520.0) / 80.0) * smoothstep((1460.0 - xs_all) / 80.0)
    vfe_x = 14.0 * ice_vfe_mask + 30.0 * (1.0 - ice_vfe_mask)
    m_sky = smoothstep((yb[None, :] - Yg + vfe_x[None, :]) / (2.0 * vfe_x[None, :]))
    mx = smoothstep((xs_all - 8.0) / 34.0) * smoothstep((w - 8.0 - xs_all) / 34.0)
    m_sky = m_sky * mx[None, :]
    a = a * (1 - m_sky[..., None]) + sky_bgr * m_sky[..., None]

    # ---------- 6. 冰山入水羽化 + 自然倒影 + 水面水平连续（消除中央水平切线） ----------
    pre = a.copy()  # 融合前快照，供倒影取样
    ice_span = smoothstep((xs_all - 490.0) / 90.0) * smoothstep((1500.0 - xs_all) / 90.0)
    # 入水线在 Y_BASE 附近做极轻微起伏，避免笔直水平切边
    yw = Y_BASE + ice_span * (2.2 * np.sin((xs_all - 560.0) * 0.017) +
                              1.2 * np.sin((xs_all - 560.0) * 0.041 + 0.6))
    Yf = np.arange(h, dtype=np.float32)[:, None]
    dy = Yf - yw[None, :]
    # 冰脚轻微起伏形变：让冰体与湖面的交界不再是笔直尺线
    disp = ice_span * (4.5 * np.sin(xs_all * 0.023) + 2.8 * np.sin(xs_all * 0.052 + 0.9))
    warp_w = (np.exp(-0.5 * ((Yf - (Y_BASE - 12.0)) / 34.0) ** 2) * ice_span[None, :])[..., None]
    ys_w = np.clip(Yf + disp[None, :] * warp_w[..., 0], 0, h - 1.001)
    y0w = np.floor(ys_w).astype(int); y1w = np.minimum(y0w + 1, h - 1)
    fw = (ys_w - y0w)[..., None]
    xi_all = np.arange(w, dtype=np.int32)[None, :]
    warped = pre[y0w, xi_all] * (1 - fw) + pre[y1w, xi_all] * fw
    a = a * (1 - warp_w) + warped * warp_w
    # 入水带竖向柔化：冰体底部与湖面色阶在 ±50px 内自然过渡
    soft = gblur(a, 3.0, 13.0)
    band = np.exp(-0.5 * (dy / 26.0) ** 2) * ice_span[None, :]
    a = a * (1 - 0.80 * band[..., None]) + soft * (0.80 * band[..., None])
    # 入水薄雾：取冰山外侧同高度雾色，轻覆水线附近，让冰脚融进湖面
    fog_col = 0.5 * pre[690:710, 430:500].mean(axis=(0, 1)) + 0.5 * pre[690:710, 1500:1570].mean(axis=(0, 1))
    fog_w = np.exp(-0.5 * ((dy - 4.0) / 22.0) ** 2) * ice_span[None, :] * 0.22
    a = a * (1 - fog_w[..., None]) + fog_col[None, None, :] * fog_w[..., None]

    # 自然倒影：压缩镜像冰体 + 横向水波位移 + 随深度衰减，与原有湖面波纹融合
    y0_r, y1_r = int(Y_BASE) + 2, min(h, int(Y_BASE) + 230)
    x0_r, x1_r = 470, 1500
    yy_r = np.arange(y0_r, y1_r, dtype=np.float32)[:, None]
    xx_r = np.arange(x0_r, x1_r, dtype=np.float32)[None, :]
    depth = yy_r - Y_BASE
    wave_dx = (1.6 + depth * 0.028) * np.sin(depth * 0.19 + xx_r * 0.011) + \
              1.1 * np.sin(depth * 0.34 - xx_r * 0.019)
    src_y = np.clip(Y_BASE - depth * 0.82, 0, h - 1.001)
    src_x = np.clip(xx_r + wave_dx, 0, w - 1.001)
    yi = np.floor(src_y).astype(int); xi = np.floor(src_x).astype(int)
    fy = (src_y - yi)[..., None]; fx = (src_x - xi)[..., None]
    xi1 = np.minimum(xi + 1, w - 1); yi1 = np.minimum(yi + 1, h - 1)
    top = pre[yi, xi] * (1 - fx) + pre[yi, xi1] * fx
    bot = pre[yi1, xi] * (1 - fx) + pre[yi1, xi1] * fx
    refl = gblur(top * (1 - fy) + bot * fy, 1.8, 3.2)
    streak = 0.55 + 0.45 * (0.5 + 0.5 * np.sin(depth * 0.43 + xx_r * 0.016)) ** 2
    ra = (0.46 * np.exp(-depth / 88.0) * streak * ice_span[None, x0_r:x1_r])[..., None]
    a[y0_r:y1_r, x0_r:x1_r] = a[y0_r:y1_r, x0_r:x1_r] * (1 - ra) + refl * ra

    # 水面横向连续：柔化旧拼接列附近残留的高频竖缝，逐行保持与两侧真实湖水一致
    water_soft = gblur(a, 6.0, 2.2)
    wm = (smoothstep((Yf - 690.0) / 40.0) * 0.50)[..., None]
    a = a * (1 - wm) + water_soft * wm
    water_broad = gblur(a, 18.0, 1.2)
    wm_b = (smoothstep((Yf - 690.0) / 40.0) * 0.28)[..., None]
    a = a * (1 - wm_b) + water_broad * wm_b
    for seam_x in (716, 1404):
        xs_s = np.arange(seam_x - 26, seam_x + 27)
        ws = (np.exp(-0.5 * ((xs_s - seam_x) / 10.0) ** 2) *
              smoothstep((Yf - 692.0) / 36.0) * 0.55)[..., None]
        sm = gblur(a[:, seam_x - 26:seam_x + 27], 8.0, 1.0)
        a[:, seam_x - 26:seam_x + 27] = a[:, seam_x - 26:seam_x + 27] * (1 - ws) + sm * ws

    # ---------- 7. 收尾 ----------
    a = np.clip(a, 8, 255)
    save_jpg(a, STATIC / 'bg-dark.jpg', prefer_q=92)
    Image.fromarray(cv2.cvtColor(np.clip(a, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)).resize(
        (1000, int(round(h * 1000 / w))), Image.LANCZOS).save(PREVIEW / 'dbg-dark.png')


def make_icon():
    im = Image.open(pick(ICON_CANDIDATES)).convert('RGB')
    im.thumbnail((640, 640), Image.Resampling.LANCZOS)
    im.save(STATIC / 'isle-icon.jpg', 'JPEG', quality=90, optimize=True, progressive=True)
    print('saved isle-icon.jpg', im.size, f'{(STATIC / "isle-icon.jpg").stat().st_size / 1024:.1f} KB')


if __name__ == '__main__':
    PREVIEW.mkdir(exist_ok=True)
    target = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if target in ('all', 'icon'):
        make_icon()
    if target in ('all', 'light'):
        make_light()
    if target in ('all', 'dark'):
        make_dark()
