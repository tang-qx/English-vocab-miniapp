"""从用户上传的参考原图制作干净的双主题场景底图与圆形封面（可复现）。

  IMG_20261225_005956.png -> src/static/isle-icon.jpg（图1 圆形冰山封面，页面圆形裁切）
  IMG_20261225_003009.png -> src/static/bg-light.jpg（去 UI，保留天空/水波/气泡/星光）
  IMG_20261225_003016.png -> src/static/bg-dark.jpg（去窗框/UI，保留真实冰山/倒影/星光）

浅色：按行左右邻域插值 + 羽化，完整保留天空与水波纹理。
深色：从参考原图干净外带重建夜空/水面基底，再按亮度差提取真实冰山、星光与
水波反光图层叠加（UI 区域掩膜排除），彻底消除展示窗方框与周围模糊补丁。
输出 JPG 控制小程序主包体积 < 2MB。
"""
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

BASE = Path(__file__).resolve().parent.parent
SRC = Path('C:/Users/tqx20/Downloads')
STATIC = BASE / 'src/static'

LIGHT = SRC / 'IMG_20261225_003009.png'
DARK = SRC / 'IMG_20261225_003016.png'
ICON = SRC / 'IMG_20261225_005956.png'


def load_bgr(path):
    return cv2.imread(str(path), cv2.IMREAD_COLOR)


def rounded(mask, x0, y0, x1, y1, radius=16, value=255):
    cv2.rectangle(mask, (x0 + radius, y0), (x1 - radius, y1), value, -1)
    cv2.rectangle(mask, (x0, y0 + radius), (x1, y1 - radius), value, -1)
    for cx, cy in ((x0 + radius, y0 + radius), (x1 - radius, y0 + radius),
                   (x0 + radius, y1 - radius), (x1 - radius, y1 - radius)):
        cv2.circle(mask, (cx, cy), radius, value, -1)


def horizontal_fill(a, x0, y0, x1, y1, pad=60, feather=28):
    """按行左右邻域插值 + 羽化（保留横向渐变与水波纹理，无矩形硬边）"""
    h, w, _ = a.shape
    x0, x1 = max(0, x0), min(w, x1)
    y0, y1 = max(0, y0), min(h, y1)
    orig = a[y0:y1, x0:x1].copy()
    fill = np.empty_like(orig)
    t = np.linspace(0.0, 1.0, x1 - x0, dtype=np.float32)[None, :, None]
    for j, y in enumerate(range(y0, y1)):
        l = a[y, max(0, x0 - pad):x0].mean(axis=0)
        r = a[y, x1:min(w, x1 + pad)].mean(axis=0)
        fill[j] = l * (1 - t[0]) + r * t[0]
    fx = np.minimum(np.arange(x1 - x0), np.arange(x1 - x0)[::-1]).astype(np.float32)
    fy = np.minimum(np.arange(y1 - y0), np.arange(y1 - y0)[::-1]).astype(np.float32)
    alpha = np.clip(fx / feather, 0, 1)[None, :, None] * np.clip(fy / feather, 0, 1)[:, None, None]
    a[y0:y1, x0:x1] = orig * (1 - alpha) + fill * alpha


def save_jpg(a, path, quality=94, max_width=1920):
    h, w = a.shape[:2]
    if w > max_width:
        scale = max_width / w
        a = cv2.resize(a, (max_width, int(round(h * scale))), interpolation=cv2.INTER_AREA)
    rgb = cv2.cvtColor(a, cv2.COLOR_BGR2RGB)
    Image.fromarray(rgb).save(path, 'JPEG', quality=quality, optimize=True, progressive=True)
    print('saved', path.name, a.shape[1], 'x', a.shape[0], f'{path.stat().st_size / 1024:.1f} KB')


def make_light():
    a = load_bgr(LIGHT)
    horizontal_fill(a, 880,  30, 1170, 310, pad=70, feather=26)
    horizontal_fill(a, 610, 255, 1440, 415, pad=70, feather=16)
    horizontal_fill(a, 760, 395, 1290, 490, pad=60, feather=16)
    horizontal_fill(a, 510, 470, 1540, 905, pad=70, feather=34)
    horizontal_fill(a, 740, 880, 1310, 1065, pad=70, feather=36)
    save_jpg(a, STATIC / 'bg-light.jpg', quality=94)


def make_dark():
    src = load_bgr(DARK).astype(np.float32)
    h, w = src.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)

    # 1) 从参考图干净左右外带重建夜空→湖面的平滑基底（逐行取样 + 纵向平滑）
    left = src[:, 20:340].mean(axis=1)
    right = src[:, 1708:2028].mean(axis=1)
    t = np.clip(xx / (w - 1), 0, 1)[:, :, None]
    surface = left[:, None, :] * (1 - t) + right[:, None, :] * t
    surface = cv2.GaussianBlur(surface, (0, 0), 26)
    # 柔和暗夜晕影（替代参考图硬边暗圆，非纯黑）
    orb = np.exp(-0.5 * (((xx - 1024.0) / 660.0) ** 2 + ((yy + 60.0) / 560.0) ** 2)).astype(np.float32)
    surface = surface * (1.0 - 0.16 * orb[:, :, None])

    # 2) 提取真实冰山、星光与水波反光（仅保留显著亮于基底的像素）
    lum = src.mean(axis=2)
    base_lum = surface.mean(axis=2)
    alpha = np.clip((lum - base_lum - 14.0) / 48.0, 0.0, 1.0)
    # 水面以下的柔和高光按较低阈值保留，延续真实水波倒影
    water = np.clip((yy - 690.0) / 120.0, 0.0, 1.0)
    alpha = np.maximum(alpha, np.clip((lum - base_lum - 8.0) / 42.0, 0.0, 1.0) * water * 0.72)
    alpha = cv2.GaussianBlur(alpha, (0, 0), 2.2)

    # 3) 精确排除 UI 笔画（窗框、红绿灯、标题、卡片亮边与文字、按钮、竖向进度条）
    #    保留玻璃卡背后透出的真实冰山亮部，使移动端中心裁切仍能看到完整冰山
    ui = np.zeros((h, w), dtype=np.uint8)
    cv2.rectangle(ui, (380, 140), (438, 1040), 255, -1)
    cv2.rectangle(ui, (1610, 140), (1668, 1040), 255, -1)
    cv2.rectangle(ui, (380, 140), (1668, 185), 255, -1)
    cv2.rectangle(ui, (380, 998), (1668, 1040), 255, -1)
    cv2.rectangle(ui, (385, 215), (1660, 250), 255, -1)
    for cx in (424, 460, 496):
        cv2.circle(ui, (cx, 200), 26, 255, -1)
    rounded(ui, 655, 265, 1395, 390, 14)
    # 整块玻璃卡（含亮边/文字）排除；随后对冰山亮部做内容修复，还原卡后完整冰山
    rounded(ui, 762, 462, 1284, 800, 22)
    # 按钮与竖向进度条
    rounded(ui, 840, 805, 1210, 970, 52)
    rounded(ui, 1505, 415, 1570, 970, 20)
    ui = cv2.dilate(ui, np.ones((7, 7), np.uint8), iterations=1)
    alpha *= (1.0 - cv2.GaussianBlur(ui.astype(np.float32) / 255.0, (0, 0), 6))

    feature = (src - surface) * alpha[:, :, None]
    # 卡后冰山在参考图中本就经磨砂玻璃柔化：按左右真实冰山翼水平插值，
    # 再按冰山轮廓（山尖→水线）裁形，避免任何矩形/圆角方框残影
    gap = np.zeros((h, w), dtype=np.uint8)
    rounded(gap, 752, 452, 1294, 810, 22)
    clear = cv2.GaussianBlur(gap.astype(np.float32) / 255.0, (0, 0), 8)[:, :, None]
    # 以参考图真实冰山翼的色温与明暗，沿山尖(1024,410)→两翼水线(650/1450,710)补全卡后冰山
    left_col = src[620:680, 690:730].mean(axis=(0, 1)) - surface[620:680, 690:730].mean(axis=(0, 1))
    right_col = src[620:680, 1320:1360].mean(axis=(0, 1)) - surface[620:680, 1320:1360].mean(axis=(0, 1))
    y_top = 410.0 + (np.abs(xx - 1024.0) / 374.0) * 300.0
    inside = np.clip((yy - y_top) / 26.0, 0.0, 1.0) * np.clip((712.0 - yy) / 58.0, 0.0, 1.0)
    # 左亮右暗的冰山切面 + 轻微纵向渐变，呈现磨砂玻璃后柔润的冰山体量
    facet = np.clip((1284.0 - xx) / 520.0, 0.15, 0.95)
    vgrad = np.clip((712.0 - yy) / 300.0, 0.45, 1.0)
    col = left_col[None, None, :] * facet[:, :, None] + right_col[None, None, :] * (1.0 - facet[:, :, None])
    fill = col * (inside * vgrad)[:, :, None]
    fill = cv2.GaussianBlur(fill, (0, 0), 16)
    feature = feature * (1.0 - clear) + fill * clear

    out = surface + feature
    # 柔化原窗框竖线在冰山翼上留下的竖直切口（仅窄带、羽化过渡）
    for cx in (405, 1643):
        x0, x1 = cx - 70, cx + 70
        band = out[520:760, x0:x1].copy()
        smooth = cv2.GaussianBlur(band, (0, 0), 22)
        wx = np.exp(-0.5 * ((np.arange(x1 - x0) - 70.0) / 32.0) ** 2).astype(np.float32)[None, :, None]
        wy = np.exp(-0.5 * ((np.arange(240) - 120.0) / 65.0) ** 2).astype(np.float32)[:, None, None]
        w = wx * wy
        out[520:760, x0:x1] = band * (1 - w) + smooth * w
    save_jpg(np.clip(out, 0, 255).astype(np.uint8), STATIC / 'bg-dark.jpg', quality=94)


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
