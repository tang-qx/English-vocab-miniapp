// 生成冰蓝极简风 tabBar 图标（81x81 PNG，3x 超采样抗锯齿，零第三方依赖）
// 用法：node scripts/gen-tabbar-icons.mjs
import fs from 'node:fs'
import path from 'node:path'
import zlib from 'node:zlib'

const SIZE = 81
const SS = 3 // 超采样倍数
const OUT = path.resolve('src/static/tabbar')
fs.mkdirSync(OUT, { recursive: true })

const NORMAL = [147, 163, 184]       // #93A3B8 浅色态未选中
const ACTIVE = [127, 179, 232]       // #7FB3E8 浅色态选中
const DARK_NORMAL = [124, 148, 172]  // #7C94AC 深色态未选中
const DARK_ACTIVE = [166, 205, 242]  // #A6CDF2 深色态选中

function distSeg(px, py, x1, y1, x2, y2) {
  const vx = x2 - x1, vy = y2 - y1
  const wx = px - x1, wy = py - y1
  const c1 = vx * wx + vy * wy
  if (c1 <= 0) return Math.hypot(px - x1, py - y1)
  const c2 = vx * vx + vy * vy
  if (c2 <= c1) return Math.hypot(px - x2, py - y2)
  const t = c1 / c2
  return Math.hypot(px - (x1 + t * vx), py - (y1 + t * vy))
}

const cap = (x, y, x1, y1, x2, y2, r) => distSeg(x, y, x1, y1, x2, y2) <= r
const disc = (x, y, cx, cy, r) => Math.hypot(x - cx, y - cy) <= r
const ring = (x, y, cx, cy, R, w) => Math.abs(Math.hypot(x - cx, y - cy) - R) <= w / 2

// 半圆弧（肩部）
function arcUpper(x, y, cx, cy, rx, ry, w) {
  if (y > cy + 1) return false
  const dx = (x - cx) / rx
  const dy = (y - cy) / ry
  const d = Math.hypot(dx, dy)
  return Math.abs(d - 1) * Math.min(rx, ry) <= w / 2
}

const shapes = {
  home: (x, y) =>
    cap(x, y, 16, 40, 40.5, 18, 2.8) ||
    cap(x, y, 40.5, 18, 65, 40, 2.8) ||
    cap(x, y, 23, 40, 23, 63, 2.8) ||
    cap(x, y, 58, 40, 58, 63, 2.8) ||
    cap(x, y, 23, 63, 58, 63, 2.8) ||
    cap(x, y, 35, 63, 35, 51, 2.4) ||
    cap(x, y, 35, 51, 46, 51, 2.4) ||
    cap(x, y, 46, 51, 46, 63, 2.4),

  records: (x, y) =>
    disc(x, y, 20, 26, 3.2) ||
    disc(x, y, 20, 40.5, 3.2) ||
    disc(x, y, 20, 55, 3.2) ||
    cap(x, y, 30, 26, 62, 26, 2.4) ||
    cap(x, y, 30, 40.5, 62, 40.5, 2.4) ||
    cap(x, y, 30, 55, 54, 55, 2.4),

  stats: (x, y) =>
    cap(x, y, 16, 64, 65, 64, 2.4) ||
    cap(x, y, 26, 62, 26, 46, 4.8) ||
    cap(x, y, 40.5, 62, 40.5, 33, 4.8) ||
    cap(x, y, 55, 62, 55, 41, 4.8),

  profile: (x, y) =>
    ring(x, y, 40.5, 29, 10, 4.4) ||
    arcUpper(x, y, 40.5, 67, 22, 22, 4.4)
}

// CRC32
const crcTable = new Uint32Array(256)
for (let n = 0; n < 256; n++) {
  let c = n
  for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1
  crcTable[n] = c >>> 0
}
function crc32(buf) {
  let c = 0xffffffff
  for (let i = 0; i < buf.length; i++) c = crcTable[(c ^ buf[i]) & 0xff] ^ (c >>> 8)
  return (c ^ 0xffffffff) >>> 0
}
function chunk(type, data) {
  const len = Buffer.alloc(4)
  len.writeUInt32BE(data.length)
  const t = Buffer.from(type, 'ascii')
  const body = Buffer.concat([t, data])
  const crc = Buffer.alloc(4)
  crc.writeUInt32BE(crc32(body))
  return Buffer.concat([len, body, crc])
}

function makePng(rgba, size) {
  const sig = Buffer.from([137, 80, 78, 71, 13, 10, 26, 10])
  const ihdr = Buffer.alloc(13)
  ihdr.writeUInt32BE(size, 0)
  ihdr.writeUInt32BE(size, 4)
  ihdr[8] = 8 // bit depth
  ihdr[9] = 6 // RGBA
  const stride = size * 4
  const raw = Buffer.alloc((stride + 1) * size)
  for (let y = 0; y < size; y++) {
    raw[y * (stride + 1)] = 0
    rgba.copy(raw, y * (stride + 1) + 1, y * stride, (y + 1) * stride)
  }
  const idat = zlib.deflateSync(raw, { level: 9 })
  return Buffer.concat([sig, chunk('IHDR', ihdr), chunk('IDAT', idat), chunk('IEND', Buffer.alloc(0))])
}

function render(fn, color) {
  const rgba = Buffer.alloc(SIZE * SIZE * 4)
  const step = 1 / SS
  for (let py = 0; py < SIZE; py++) {
    for (let px = 0; px < SIZE; px++) {
      let hits = 0
      for (let sy = 0; sy < SS; sy++) {
        for (let sx = 0; sx < SS; sx++) {
          if (fn((px + (sx + 0.5) * step), (py + (sy + 0.5) * step))) hits++
        }
      }
      const i = (py * SIZE + px) * 4
      rgba[i] = color[0]
      rgba[i + 1] = color[1]
      rgba[i + 2] = color[2]
      rgba[i + 3] = Math.round((hits / (SS * SS)) * 255)
    }
  }
  return makePng(rgba, SIZE)
}

for (const [name, fn] of Object.entries(shapes)) {
  fs.writeFileSync(path.join(OUT, `${name}.png`), render(fn, NORMAL))
  fs.writeFileSync(path.join(OUT, `${name}-active.png`), render(fn, ACTIVE))
  fs.writeFileSync(path.join(OUT, `${name}-dark.png`), render(fn, DARK_NORMAL))
  fs.writeFileSync(path.join(OUT, `${name}-dark-active.png`), render(fn, DARK_ACTIVE))
  console.log('gen', name, 'normal + active + dark + dark-active')
}
