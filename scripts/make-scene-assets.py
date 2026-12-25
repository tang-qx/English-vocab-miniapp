"""从用户上传的参考原图制作干净的双主题场景底图与圆形封面（可复现）。

  IMG_20261225_005956.png  -> src/static/isle-icon.jpg（图1 圆形冰山封面）
  IMG_20261225_003009.png  -> src/static/bg-light.jpg（浅色参考图去 UI）
  IMG_20261225_182740.png  -> src/static/bg-dark.jpg（深色参考图去展示窗/UI，保留完整冰山）

原则：
- 浅色：核心区完全擦除 UI（含阴影/高光边），过渡带羽化；水面用同排真实波纹镜像平铺。
- 深色：以展示窗内的真实冰山湖面为主场景，左右外带仅做低频色阶衔接并保留高频冰山/星光，
  彻底消除展示窗竖框、顶栏与面板色差，不做任何大面积模糊补丁。
输出 JPG 控制小程序主包 < 2MB。
"""
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

BASE = Path(__file__).resolve().parent.parent
SRC = Path('C:/Users/tqx20/Downloads')
STATIC = BASE / 'src/static'

LIGHT = SRC / 'IMG_20261225_003009.png'
DARK = SRC / 'IMG_20261225_182740.png'
ICON = SRC / 'IMG_20261225_005956.png'


def load_bgr(path):
    return cv2.imread(str(path), cv2.IMREAD_COLOR)


def rounded(mask, x0, y0, x1, y1, radius=16, value=255):
    cv2.rectangle(mask, (x0 + radius, y0), (x1 - radius, y1), value, -1)
    cv2.rectangle(mask, (x0, y0 + radius), (x1, y1 - radius), value, -1)
    for cx, cy in ((x0 + radius, y0 + radius), (x1 - radius, y0 + radius),
                   (x0 + radius, y1 - radius), (x1 - radius, y1 - radius)):
        cv2.circle(mask, (cx, cy), radius, value, -1)


def core_alpha(a, x0, y0, x1, y1, feather):
    """扩展区域坐标与 alpha：核心 [x0,x1]×[y0,y1] 内 alpha=1，向外 feather 衰减到 0"""
    h, w, _ = a.shape
    X0, X1 = max(0, x0 - feather), min(w, x1 + feather)
    Y0, Y1 = max(0, y0 - feather), min(h, y1 + feather)
    dx = np.minimum(np.arange(X0, X1) - (x0 - feather), (x1 + feather) - np.arange(X0, X1)).astype(np.float32)
    dy = np.minimum(np.arange(Y0, Y1) - (y0 - feather), (y1 + feather) - np.arange(Y0, Y1)).astype(np.float32)
    alpha = np.clip(np.minimum(dx[None, :], dy[:, None]) / feather, 0.0, 1.0)[:, :, None]
    return X0, Y0, X1, Y1, alpha


def horizontal_fill(a, x0, y0, x1, y1, pad=70, feather=18):
    """按行左右邻域插值 + 羽化（适合平滑天空与缓慢渐变）"""
    X0, Y0, X1, Y1, alpha = core_alpha(a, x0, y0, x1, y1, feather)
    h, w, _ = a.shape
    orig = a[Y0:Y1, X0:X1].copy()
    fill = np.empty_like(orig)
    xs = np.linspace(0.0, 1.0, X1 - X0, dtype=np.float32)[None, :, None]
    for j, y in enumerate(range(Y0, Y1)):
        l = a[y, max(0, X0 - pad):X0].mean(axis=0)
        r = a[y, X1:min(w, X1 + pad)].mean(axis=0)
        fill[j] = l * (1 - xs[0]) + r * xs[0]
    a[Y0:Y1, X0:X1] = np.clip(orig * (1 - alpha) + fill * alpha, 0, 255).astype(np.uint8)


def vertical_fill(a, x0, y0, x1, y1, pad=26, feather=12):
    """按列上下邻域插值（适合清除横向条带）"""
    X0, Y0, X1, Y1, alpha = core_alpha(a, x0, y0, x1, y1, feather)
    h, w, _ = a.shape
    orig = a[Y0:Y1, X0:X1].copy()
    fill = np.empty_like(orig)
    ys = np.linspace(0.0, 1.0, Y1 - Y0, dtype=np.float32)[:, None, None]
    for j, x in enumerate(range(X0, X1)):
        t = a[max(0, Y0 - pad):Y0, x].mean(axis=0)
        b = a[Y1:min(h, Y1 + pad), x].mean(axis=0)
        fill[:, j] = t * (1 - ys[:, 0]) + b * ys[:, 0]
    a[Y0:Y1, X0:X1] = np.clip(orig * (1 - alpha) + fill * alpha, 0, 255).astype(np.uint8)


def water_tile_fill(a, x0, y0, x1, y1, src_x0, src_x1, feather=12):
    """用同排干净水波条带镜像平铺补齐，保持波纹锐利连续（无插值横条）"""
    X0, Y0, X1, Y1, alpha = core_alpha(a, x0, y0, x1, y1, feather)
    src = a[Y0:Y1, src_x0:src_x1]
    tiles, flip = [], False
    while sum(t.shape[1] for t in tiles) < X1 - X0:
        tiles.append(src[:, ::-1] if flip else src)
        flip = not flip
    fill = np.concatenate(tiles, axis=1)[:, :X1 - X0].astype(np.float32)
    # 逐行亮度对齐左右真实邻域，保留波纹纹理同时消除矩形色块
    l = a[Y0:Y1, max(0, X0 - 80):X0].mean(axis=1)
    r = a[Y0:Y1, X1:min(a.shape[1], X1 + 80)].mean(axis=1)
    delta = ((l + r) * 0.5 - fill.mean(axis=1))[:, None, :]
    fill = np.clip(fill + delta, 0, 255)
    orig = a[Y0:Y1, X0:X1].copy()
    a[Y0:Y1, X0:X1] = np.clip(orig * (1 - alpha) + fill * alpha, 0, 255).astype(np.uint8)


def inpaint_mask(a, mask, radius=4):
    a[:] = cv2.inpaint(a, mask, radius, cv2.INPAINT_TELEA)


def save_jpg(a, path, quality=92, max_width=1920):
    h, w = a.shape[:2]
    if w > max_width:
        scale = max_width / w
        a = cv2.resize(a, (max_width, int(round(h * scale))), interpolation=cv2.INTER_AREA)
    rgb = cv2.cvtColor(a, cv2.COLOR_BGR2RGB)
    Image.fromarray(rgb).save(path, 'JPEG', quality=quality, optimize=True, progressive=True)
    print('saved', path.name, a.shape[1], 'x', a.shape[0], f'{path.stat().st_size / 1024:.1f} KB')


def make_light():
    a = load_bgr(LIGHT)
    # 顶部圆形封面 + 标题 + 中文副标题（核心区含阴影完全擦除）
    horizontal_fill(a, 895,  55, 1155, 315, pad=80, feather=18)
    horizontal_fill(a, 665, 320, 1390, 415, pad=80, feather=16)
    horizontal_fill(a, 805, 415, 1250, 475, pad=80, feather=14)
    # 中央玻璃卡（含外发光与投影）：天空段按行插值，水波段用同排真实波纹平铺
    horizontal_fill(a, 515, 455, 1535, 830, pad=90, feather=16)
    water_tile_fill(a, 515, 820, 1535, 900, 90, 505, feather=12)
    # 开始学习胶囊按钮（含外发光与投影）：同排真实水波纹理补齐
    water_tile_fill(a, 765, 900, 1285, 1068, 90, 505, feather=12)
    save_jpg(a, STATIC / 'bg-light.jpg')


def make_dark():
    src = load_bgr(DARK)
    h, w, _ = src.shape
    a = src.copy()

    # 1) 展示窗顶栏细线（y=173..177 / y=223..226）与三色圆点：只修复窄笔画，保留上方真实冰山尖
    lines = np.zeros((h, w), dtype=np.uint8)
    cv2.rectangle(lines, (434, 171), (1625, 179), 255, -1)
    cv2.rectangle(lines, (434, 221), (1625, 229), 255, -1)
    # 左右细框 / 底边细线
    cv2.rectangle(lines, (433, 172), (441, 1012), 255, -1)
    cv2.rectangle(lines, (1618, 172), (1626, 1012), 255, -1)
    cv2.rectangle(lines, (434, 1002), (1625, 1012), 255, -1)
    for cx in (470, 500, 530):
        cv2.circle(lines, (cx, 200), 22, 255, -1)
    inpaint_mask(a, lines, radius=6)

    # 1b) 展示窗顶栏半透明暗条：按行左右同高度夜空插值彻底擦除，随后贴回真实冰山尖
    peak = src[70:182, 840:1240].copy()
    horizontal_fill(a, 434, 168, 1625, 234, pad=80, feather=14)
    # 只看亮于夜空的冰山像素，羽化贴回，保留原图立体冰山尖纹理
    peak_lum = peak.mean(axis=2).astype(np.float32)
    bg_lum = a[70:182, 840:1240].mean(axis=2).astype(np.float32)
    p_alpha = np.clip((peak_lum - bg_lum - 6.0) / 26.0, 0.0, 1.0)
    p_alpha[:8] *= np.linspace(0, 1, 8)[:, None]
    p_alpha[-14:] *= np.linspace(1, 0, 14)[:, None]
    p_alpha[:, :10] *= np.linspace(0, 1, 10)[None, :]
    p_alpha[:, -10:] *= np.linspace(1, 0, 10)[None, :]
    a[70:182, 840:1240] = np.clip(
        a[70:182, 840:1240].astype(np.float32) * (1 - p_alpha[:, :, None]) + peak.astype(np.float32) * p_alpha[:, :, None],
        0, 255).astype(np.uint8)

    # 2) 标题文字（夜空平滑，保留两侧星光）
    horizontal_fill(a, 715, 295, 1345, 370, pad=70, feather=14)

    # 3) 整块玻璃卡（含亮边/文字/磨砂白光/底部辉光）彻底擦除：
    #    用两侧真实冰山翼的低频色阶按行续接，自然延续冰山体量与水线，绝不留矩形边
    low = cv2.GaussianBlur(a.astype(np.float32), (0, 0), 30)
    X0, Y0, X1, Y1, alpha = core_alpha(a, 790, 470, 1280, 775, 44)
    fill = np.empty_like(low[Y0:Y1, X0:X1])
    for j, y in enumerate(range(Y0, Y1)):
        l = low[y, max(0, X0 - 120):X0].mean(axis=0)
        r = low[y, X1:min(w, X1 + 120)].mean(axis=0)
        t = np.linspace(0.0, 1.0, X1 - X0, dtype=np.float32)[:, None]
        fill[j] = l * (1 - t) + r * t
    base = a.astype(np.float32)
    base[Y0:Y1, X0:X1] = base[Y0:Y1, X0:X1] * (1 - alpha) + fill * alpha
    a = np.clip(base, 0, 255).astype(np.uint8)

    # 4) 底部按钮与右侧竖向进度条：同排真实水波 / 邻域插值补齐
    water_tile_fill(a, 880, 820, 1180, 920, 620, 880, feather=12)
    horizontal_fill(a, 1500, 450, 1555, 910, pad=36, feather=8)

    # 5) 消除展示窗面板与外带的低频色差（竖方框痕迹）：
    #    内带 x=445..1615 原样保留（真实冰山/水波/星光，锐利不模糊）；
    #    左右外带仅重算低频色阶，叠加原图高频细节（远处冰山/星光/气泡依旧清晰）。
    low = cv2.GaussianBlur(a.astype(np.float32), (0, 0), 36)
    hf = a.astype(np.float32) - low
    out = a.astype(np.float32).copy()
    for side in ('left', 'right'):
        if side == 'left':
            xs = np.arange(0, 445, dtype=np.float32)
            inner_lf = low[:, 460:520].mean(axis=1)      # (h,3)
            outer_lf = low[:, 20:120].mean(axis=1)
            t = np.clip(xs / 445.0, 0, 1)[None, :, None]
            t = t * t * (3 - 2 * t)                       # smoothstep
            band_low = outer_lf[:, None, :] * (1 - t) + inner_lf[:, None, :] * t
            # 靠近窗框处衰减高频，避免细线残留；远处保留真实冰山/气泡高频
            hf_fade = np.clip((330.0 - xs) / 130.0, 0, 1)[None, :, None]
            out[:, :445] = band_low + hf[:, :445] * hf_fade
        else:
            xs = np.arange(1615, w, dtype=np.float32)
            inner_lf = low[:, 1540:1600].mean(axis=1)
            outer_lf = low[:, w - 120:w - 20].mean(axis=1)
            t = np.clip((xs - 1615) / (w - 1615), 0, 1)[None, :, None]
            t = t * t * (3 - 2 * t)
            band_low = inner_lf[:, None, :] * (1 - t) + outer_lf[:, None, :] * t
            hf_fade = np.clip((xs - 1730.0) / 130.0, 0, 1)[None, :, None]
            out[:, 1615:] = band_low + hf[:, 1615:] * hf_fade
    save_jpg(np.clip(out, 0, 255).astype(np.uint8), STATIC / 'bg-dark.jpg')


def make_icon():
    im = Image.open(ICON).convert('RGB')
    im.thumbnail((640, 640), Image.Resampling.LANCZOS)
    im.save(STATIC / 'isle-icon.jpg', 'JPEG', quality=90, optimize=True, progressive=True)
    print('saved isle-icon.jpg', im.size, f'{(STATIC / "isle-icon.jpg").stat().st_size / 1024:.1f} KB')


if __name__ == '__main__':
    STATIC.mkdir(parents=True, exist_ok=True)
    make_icon()
    make_light()
    make_dark()
