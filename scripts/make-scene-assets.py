"""从用户上传的参考原图制作干净的双主题场景底图与圆形封面（可复现）。

  IMG_20261225_005956.png -> src/static/isle-icon.png（原图直接保留）
  IMG_20261225_003009.png -> src/static/bg-light.png（去 UI，保留天空/水波/气泡/星光）
  IMG_20261225_003016.png -> src/static/bg-dark.png（去 UI/窗框，保留冰湖/冰山/倒影/星光）

对 UI 区域做「扩大掩膜 + 邻域插值 + 边缘羽化」修复，保留原图真实冰山与水面质感。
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


def save_bgr(a, path):
    cv2.imwrite(str(path), a, [cv2.IMWRITE_PNG_COMPRESSION, 7])
    print('saved', path.name, a.shape[1], 'x', a.shape[0])


def soft_fill_h(a, x0, y0, x1, y1, pad=50, feather=24):
    """按行左右邻域插值填充，边缘 feather 羽化融合（保留横向渐变与纹理）"""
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


def soft_fill_v(a, x0, y0, x1, y1, pad=36, feather=24):
    """按列上下邻域插值填充，边缘 feather 羽化融合（保留横向水波形态）"""
    h, w, _ = a.shape
    x0, x1 = max(0, x0), min(w, x1)
    y0, y1 = max(0, y0), min(h, y1)
    orig = a[y0:y1, x0:x1].copy()
    top = a[max(0, y0 - pad):y0, x0:x1].mean(axis=0) if y0 > 0 else None
    bottom = a[y1:min(h, y1 + pad), x0:x1].mean(axis=0) if y1 < h else None
    if top is None:
        top = bottom
    if bottom is None:
        bottom = top
    t = np.linspace(0.0, 1.0, y1 - y0, dtype=np.float32)[:, None, None]
    fill = top[None, :, :] * (1 - t) + bottom[None, :, :] * t
    fx = np.minimum(np.arange(x1 - x0), np.arange(x1 - x0)[::-1]).astype(np.float32)
    fy = np.minimum(np.arange(y1 - y0), np.arange(y1 - y0)[::-1]).astype(np.float32)
    alpha = np.clip(fx / feather, 0, 1)[None, :, None] * np.clip(fy / feather, 0, 1)[:, None, None]
    a[y0:y1, x0:x1] = orig * (1 - alpha) + fill * alpha


def make_light():
    a = load_bgr(LIGHT)
    # 圆形封面 / 标题 / 中文句 / 玻璃卡：天空平滑，逐行水平插值 + 羽化
    soft_fill_h(a, 870,  40, 1180, 315, pad=70, feather=22)
    soft_fill_h(a, 630, 290, 1420, 410, pad=70, feather=22)
    soft_fill_h(a, 790, 395, 1260, 480, pad=60, feather=20)
    soft_fill_h(a, 515, 470, 1535, 910, pad=70, feather=32)
    # 按钮：逐行左右插值更贴合横向水波纹理 + 羽化
    soft_fill_h(a, 745, 890, 1305, 1065, pad=70, feather=36)
    save_bgr(a, STATIC / 'bg-light.png')


def soft_iceberg_blur(a, x0, y0, x1, y1, pad=36, feather=46, sigma=26):
    """中央卡片区：按列从上方山尖/暗空向下方湖面渐隐，再高斯柔化，
    形成冰山在玻璃后隐约透出的自然光影（无几何硬边、无原文字）"""
    h, w, _ = a.shape
    orig = a[y0:y1, x0:x1].copy()
    top = a[y0 - pad:y0, x0:x1].mean(axis=0)
    bottom = a[y1:y1 + pad, x0:x1].mean(axis=0)
    t = np.linspace(0.0, 1.0, y1 - y0, dtype=np.float32)[:, None, None]
    fill = top[None, :, :] * (1 - t) + bottom[None, :, :] * t
    fill = cv2.GaussianBlur(fill, (0, 0), sigma) * 0.88
    fx = np.minimum(np.arange(x1 - x0), np.arange(x1 - x0)[::-1]).astype(np.float32)
    fy = np.minimum(np.arange(y1 - y0), np.arange(y1 - y0)[::-1]).astype(np.float32)
    alpha = np.clip(fx / feather, 0, 1)[None, :, None] * np.clip(fy / feather, 0, 1)[:, None, None]
    a[y0:y1, x0:x1] = orig * (1 - alpha) + fill * alpha


def make_dark():
    a = load_bgr(DARK)
    # 展示窗框与红绿灯：邻域羽化插值（细线掩膜修复会沿边框扩散，残影更明显）
    soft_fill_h(a, 340, 145,  470, 1088, pad=28, feather=20)
    soft_fill_h(a, 1585, 145, 1720, 1088, pad=28, feather=20)
    soft_fill_v(a, 340, 130, 1720,  215, pad=20, feather=16)
    soft_fill_v(a, 340, 1025, 1720, 1088, pad=20, feather=16)
    soft_fill_v(a, 350, 175, 1710,  265, pad=34, feather=14)
    soft_fill_h(a, 375, 160,  560,  250, pad=35, feather=20)
    # 标题
    soft_fill_h(a, 640, 265, 1410, 415, pad=70, feather=24)
    # 中央卡片：整块擦除原文字与亮边，保留冰山向湖面渐隐的自然光影（DOM 卡片叠加其上）
    soft_iceberg_blur(a, 755, 445, 1305, 810, pad=36, feather=38, sigma=30)
    # 按钮：逐行水平插值保留湖面横纹
    soft_fill_h(a, 830, 790, 1220, 940, pad=55, feather=32)
    # 竖向发光进度条：细竖条，水平插值
    soft_fill_h(a, 1480, 430, 1605, 950, pad=38, feather=20)
    save_bgr(a, STATIC / 'bg-dark.png')


def make_icon():
    im = Image.open(ICON).convert('RGBA')
    im.save(STATIC / 'isle-icon.png', optimize=True)
    print('saved isle-icon.png', im.size)


if __name__ == '__main__':
    STATIC.mkdir(parents=True, exist_ok=True)
    make_icon()
    make_light()
    make_dark()
