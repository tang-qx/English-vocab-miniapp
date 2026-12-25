<template>
  <view class="page index-page" :class="themeClass">
    <!-- 场景底图：由参考原图去 UI 修复而成（非 CSS 几何重画），双端 <image> 兼容 -->
    <view class="scene" aria-hidden="true">
      <image
        class="scene__bg"
        :src="bgImage"
        mode="aspectFill"
      />
    </view>

    <!-- 右上角仅保留太阳/月亮主题切换，H5 首页无深色导航条与重复标题 -->
    <view class="top-bar">
      <theme-toggle />
    </view>

    <!-- 顶部居中：图1 圆形冰山封面 + 干净品牌层级 -->
    <view class="hero anim-float-up">
      <view class="hero__cover">
        <image
          v-if="coverImage"
          class="hero__cover-image"
          :src="coverImage"
          mode="aspectFill"
        />
        <view v-else class="hero__water">
          <view class="hero__ripple hero__ripple--outer"></view>
          <view class="hero__ripple hero__ripple--mid"></view>
          <view class="hero__ripple hero__ripple--inner"></view>
        </view>
      </view>
      <text class="hero__brand">词落屿</text>
      <text class="hero__en">Words on the Isle</text>
      <text class="hero__title">Words beneath the surface.</text>
      <text class="hero__motto-cn">每一个单词，都藏着一座冰山</text>
    </view>

    <!-- 中间宽幅 DOM 玻璃单词卡：浅色左文右环 / 深色居中文字 + 右侧发光进度 -->
    <view class="stage anim-float-up">
      <view class="preview-card card-shadow">
        <view class="preview-card__body">
          <view class="preview-card__head">
            <text class="preview-card__word">{{ previewWord.word }}</text>
            <text class="preview-card__phonetic" v-if="previewWord.phonetic">{{ previewWord.phonetic }}</text>
          </view>
          <text class="preview-card__meaning">{{ previewWord.meaning }}</text>
          <text class="preview-card__example" v-if="previewWord.example">{{ previewWord.example }}</text>
        </view>
        <view class="preview-card__ring" :style="{ backgroundImage: ringGradient }"></view>
        <view class="preview-card__bar">
          <view class="preview-card__bar-glow" :style="{ height: barHeight }"></view>
        </view>
      </view>
    </view>

    <!-- 底部：宽胶囊开始学习按钮 + 极淡一行今日记录入口 -->
    <view class="index-page__footer anim-float-up">
      <button
        class="btn-primary"
        :class="{ 'btn-primary--disabled': !hasPlan }"
        :disabled="!hasPlan"
        hover-class="btn-primary--active"
        @click="startStudy"
      >{{ hasPlan ? '开始学习' : '今日已完成' }}</button>

      <view class="today-entry" hover-class="today-entry--active" @click="openRecords">
        <text class="today-entry__text">今日学习记录 · 去记录页</text>
      </view>
    </view>
  </view>
</template>

<script setup>
import { computed, ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import ThemeToggle from '../../components/ThemeToggle.vue'
import vocab from '../../data/index.js'
import { isDue, localToday } from '../../engine/srs.js'
import { planSession } from '../../engine/session.js'
import * as repository from '../../storage/repository.js'
import { localNowIso } from '../../utils/format.js'
import { setPendingSession } from '../../utils/sessionBus.js'
import { useTheme } from '../../utils/theme.js'

const { themeClass, isDark } = useTheme()

// 底图与圆形封面均为参考原图制作的分层素材（src/static/），非 CSS 几何重画
const bgImage = computed(() => isDark.value ? '/static/bg-dark.png' : '/static/bg-light.png')
const coverImage = '/static/isle-icon.png'

const progressMap = ref({})
const records = ref([])
const today = localToday()
const vocabTotal = vocab.length

const currentPlan = computed(() => planSession({
  vocab,
  progressMap: progressMap.value,
  today
}))

const hasPlan = computed(() => currentPlan.value.newWords.length + currentPlan.value.reviewWords.length > 0)
const dueCount = computed(() => Object.values(progressMap.value).filter((p) => isDue(p, today)).length)
const masteredCount = computed(() => Object.values(progressMap.value).filter((p) => p && p.stage >= 5).length)
const islePercent = computed(() => vocabTotal ? Math.min(100, Math.round((masteredCount.value / vocabTotal) * 100)) : 0)

// 浅色环形进度：轨道即柔和雾蓝（0% 时与图2 一致），有进度时弧线加深
const ringGradient = computed(() => {
  const deg = Math.round((islePercent.value / 100) * 360)
  return `conic-gradient(from -90deg, var(--accent) 0deg, var(--accent) ${deg}deg, var(--ring-track) ${deg}deg, var(--ring-track) 360deg)`
})

// 深色竖向发光进度：保底 24% 中央柔光段对齐参考图，真实进度更高时随之增长
const barHeight = computed(() => `${Math.max(24, islePercent.value)}%`)

// 首页示例词固定为 balance（优先取词库真实数据，严格对齐参考图文案与音标）
const previewWord = computed(() => {
  const entry = vocab.find((w) => w.word === 'balance')
  return {
    word: entry?.word || 'balance',
    phonetic: entry?.phonetic || '/ˈbæləns/',
    meaning: 'n. 平衡；余额',
    example: 'You must keep a balance.'
  }
})

function refresh() {
  progressMap.value = repository.getAllProgress() || {}
  records.value = repository.getAllRecords() || []
}

onShow(refresh)

function openRecords() {
  uni.switchTab({ url: '/pages/records/records' })
}

function startStudy() {
  const planned = planSession({ vocab, progressMap: progressMap.value, today })
  if (!planned.newWords.length && !planned.reviewWords.length) return
  setPendingSession({
    planned,
    startedAt: localNowIso(),
    progressMap: progressMap.value
  })
  uni.navigateTo({ url: '/pages/study/study' })
}
</script>

<style>
/* ============================================================
 * 首页视觉：参考图底图（bg-light / bg-dark）+ 真实 DOM 交互组件
 * 桌面端最大宽度居中，移动端单列居中，一屏一个重点
 * ============================================================ */
.page.index-page {
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  gap: 24px;
  overflow: hidden;
  min-height: 100vh;
  padding: 56px var(--space-page) 20px;
}

.index-page::after {
  display: none;
}

/* 底图铺满场景，保留原图天空、冰山、水面波纹、气泡与星光 */
.scene {
  position: absolute;
  left: 0;
  right: 0;
  top: 0;
  bottom: 0;
  overflow: hidden;
  pointer-events: none;
  z-index: 0;
}

.scene__bg {
  position: absolute;
  left: 0;
  top: 0;
  width: 100%;
  height: 100%;
  display: block;
}

.top-bar,
.hero,
.stage,
.index-page__footer {
  position: relative;
  z-index: 1;
}

.top-bar {
  position: absolute;
  top: calc(var(--status-bar-height, 0px) + 12px);
  right: 16px;
  display: flex;
  justify-content: flex-end;
}

/* ---------- 顶部 hero ---------- */
.hero {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
}

.hero__cover {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  overflow: hidden;
  box-shadow: var(--shadow-card);
  border: 1px solid var(--cover-ring);
}

.hero__cover-image {
  width: 100%;
  height: 100%;
  display: block;
}

.hero__water {
  position: relative;
  width: 100%;
  height: 100%;
  border-radius: 50%;
  background: radial-gradient(circle at 50% 38%, var(--bg-card-strong) 0%, var(--bg-tint) 52%, var(--accent-soft) 100%);
}

.hero__ripple {
  position: absolute;
  left: 50%;
  top: 50%;
  border-radius: 50%;
  border: 1px solid var(--water-line);
  transform: translate(-50%, -50%);
}

.hero__ripple--outer { width: 76px; height: 76px; opacity: 0.55; }
.hero__ripple--mid { width: 52px; height: 52px; opacity: 0.7; }
.hero__ripple--inner { width: 28px; height: 28px; opacity: 0.9; }

.hero__brand {
  margin-top: 10px;
  font-size: 21px;
  font-weight: 600;
  color: var(--text-primary);
  letter-spacing: 4px;
  line-height: 1.25;
}

.hero__en {
  margin-top: 2px;
  font-size: 10px;
  font-weight: 400;
  color: var(--accent-deep);
  letter-spacing: 2px;
  line-height: 1.3;
}

.hero__title {
  margin-top: 6px;
  font-size: 20px;
  font-weight: 500;
  color: var(--text-primary);
  letter-spacing: 0.2px;
  line-height: 1.3;
}

.hero__motto-cn {
  margin-top: 3px;
  font-size: 12px;
  font-weight: 400;
  color: var(--text-secondary);
  letter-spacing: 0.6px;
  line-height: 1.4;
}

/* ---------- 中间 DOM 玻璃单词卡 ---------- */
.stage {
  width: 100%;
  display: flex;
  justify-content: center;
}

.preview-card {
  width: 100%;
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.80) 0%, rgba(255, 255, 255, 0.62) 55%, rgba(235, 245, 255, 0.68) 100%);
  border-radius: 22px;
  border: 1px solid rgba(255, 255, 255, 0.94);
  padding: 24px 22px;
  display: flex;
  align-items: center;
  gap: 14px;
  min-height: 150px;
  box-shadow: 0 12px 34px rgba(127, 179, 232, 0.20), inset 0 1px 0 rgba(255, 255, 255, 0.98), inset 0 0 22px rgba(255, 255, 255, 0.42);
}

.preview-card__body {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 7px;
}

.preview-card__head {
  display: flex;
  align-items: baseline;
  flex-wrap: wrap;
  gap: 8px;
}

.preview-card__word {
  font-size: 36px;
  font-weight: 500;
  color: #24384D;
  line-height: 1.2;
  word-break: break-word;
}

.preview-card__phonetic {
  font-size: 13px;
  font-weight: 400;
  color: #7E93A8;
  line-height: 1.4;
}

.preview-card__meaning {
  font-size: 15px;
  font-weight: 400;
  color: #2C3E50;
  line-height: 1.5;
}

.preview-card__example {
  font-size: 13px;
  font-weight: 400;
  color: #566B80;
  line-height: 1.5;
}

/* 浅色：右侧柔和雾蓝环形进度（透明内孔，不遮玻璃质感） */
.preview-card__ring {
  flex: none;
  width: 86px;
  height: 86px;
  border-radius: 50%;
  -webkit-mask: radial-gradient(farthest-side, transparent calc(100% - 9px), #000 calc(100% - 8px));
  mask: radial-gradient(farthest-side, transparent calc(100% - 9px), #000 calc(100% - 8px));
}

/* 深色：右侧竖向发光进度（浅色隐藏） */
.preview-card__bar {
  display: none;
}

/* ---------- 底部按钮与极淡记录入口 ---------- */
.index-page__footer {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}

.btn-primary {
  width: 220px;
  height: 50px;
  line-height: 50px;
  padding: 0 28px;
  background: var(--btn-bg);
  color: var(--text-on-accent);
  border: none;
  border-radius: var(--radius-btn);
  font-size: 16px;
  font-weight: 500;
  letter-spacing: 1px;
  box-shadow: var(--shadow-btn);
  transition: background var(--motion-fast) ease, box-shadow var(--motion-fast) ease;
}

.btn-primary::after {
  border: none;
}

.btn-primary--active {
  background: var(--accent-deep);
}

.btn-primary--disabled {
  background: var(--bg-tint);
  color: var(--text-hint);
  box-shadow: none;
}

.today-entry {
  padding: 2px 12px;
}

.today-entry__text {
  font-size: 11px;
  font-weight: 400;
  color: var(--text-hint);
  opacity: 0.8;
  letter-spacing: 0.4px;
}

.today-entry--active .today-entry__text {
  opacity: 1;
}

/* ============================================================
 * 深色首页：bg-dark.png 底图 + 发光冰蓝玻璃卡 + 竖向发光进度
 * ============================================================ */
/* 深色下隐藏圆形封面，由底图真实冰山承接图3顶部视觉 */
.theme-dark .hero__cover {
  display: none;
}

.theme-dark .hero__brand {
  margin-top: 0;
  color: #F2F8FF;
  text-shadow: 0 2px 12px rgba(10, 20, 34, 0.7);
}

.theme-dark .hero__en {
  color: #A6CDF2;
  text-shadow: 0 1px 10px rgba(10, 20, 34, 0.7);
}

.theme-dark .hero__title {
  color: #F4F9FF;
  text-shadow: 0 2px 14px rgba(10, 20, 34, 0.7);
}

.theme-dark .hero__motto-cn {
  color: rgba(205, 226, 246, 0.8);
  text-shadow: 0 1px 10px rgba(10, 20, 34, 0.72);
}

.theme-dark .stage {
  width: calc(100% + 20px);
}

.theme-dark .preview-card {
  background: linear-gradient(135deg, rgba(52, 80, 112, 0.56) 0%, rgba(28, 48, 72, 0.64) 100%);
  border: 1px solid rgba(166, 205, 242, 0.46);
  box-shadow: 0 12px 34px rgba(8, 20, 36, 0.34), 0 0 22px rgba(166, 205, 242, 0.18), inset 0 1px 0 rgba(230, 244, 255, 0.28), inset 0 0 20px rgba(166, 205, 242, 0.10);
  padding: 24px 28px;
  min-height: 158px;
  text-align: center;
}

.theme-dark .preview-card__body {
  align-items: center;
  gap: 6px;
}

.theme-dark .preview-card__head {
  width: 100%;
  justify-content: center;
  flex-wrap: nowrap;
}

.theme-dark .preview-card__word {
  font-size: 38px;
  font-weight: 500;
  color: #F4F9FF;
  white-space: nowrap;
}

.theme-dark .preview-card__phonetic {
  color: rgba(196, 220, 242, 0.72);
}

.theme-dark .preview-card__meaning {
  font-size: 15px;
  color: #E6F2FD;
}

.theme-dark .preview-card__example {
  font-size: 13px;
  color: rgba(205, 225, 244, 0.82);
}

.theme-dark .preview-card__ring {
  display: none;
}

.theme-dark .preview-card__bar {
  display: flex;
  flex: none;
  align-items: center;
  justify-content: center;
  width: 9px;
  height: 150px;
  border-radius: 999px;
  background: rgba(166, 205, 242, 0.26);
  box-shadow: 0 0 12px rgba(166, 205, 242, 0.24), inset 0 0 4px rgba(230, 244, 255, 0.22);
}

.theme-dark .preview-card__bar-glow {
  width: 9px;
  border-radius: 999px;
  background: linear-gradient(180deg, rgba(166, 205, 242, 0.1) 0%, #CBE7FF 50%, rgba(166, 205, 242, 0.1) 100%);
  box-shadow: 0 0 14px rgba(166, 205, 242, 0.8), 0 0 26px rgba(166, 205, 242, 0.42);
}

.theme-dark .btn-primary {
  background: linear-gradient(180deg, #DDEEFF 0%, #A9D0F3 100%);
  color: #16283B;
  box-shadow: 0 0 18px rgba(166, 205, 242, 0.45), 0 8px 24px rgba(8, 20, 36, 0.24);
}

.theme-dark .today-entry__text {
  color: rgba(196, 220, 242, 0.55);
}

/* ============================================================
 * 桌面端：底图全幅铺开，内容按参考图比例居中（最大宽度 480px）
 * ============================================================ */
@media (min-width: 520px) {
  .page.index-page {
    max-width: none;
    padding: 28px 24px 16px;
    gap: 24px;
  }

  .scene {
    position: fixed;
    width: 100vw;
    height: 100vh;
  }

  .top-bar {
    left: 50%;
    right: auto;
    transform: translateX(-50%);
    width: min(480px, 100%);
    padding-right: 4px;
  }

  .hero,
  .stage,
  .index-page__footer {
    width: 100%;
    max-width: 480px;
  }

  .hero__cover {
    width: 100px;
    height: 100px;
  }

  .hero__brand {
    margin-top: 10px;
    font-size: 25px;
  }

  .hero__en {
    font-size: 11px;
  }

  .hero__title {
    margin-top: 6px;
    font-size: 24px;
  }

  .hero__motto-cn {
    font-size: 14px;
  }

  .preview-card {
    min-height: 180px;
    padding: 30px 36px;
    gap: 24px;
  }

  .preview-card__word {
    font-size: 48px;
  }

  .preview-card__phonetic {
    font-size: 15px;
  }

  .preview-card__meaning {
    font-size: 18px;
  }

  .preview-card__example {
    font-size: 15px;
  }

  .preview-card__ring {
    width: 110px;
    height: 110px;
    -webkit-mask: radial-gradient(farthest-side, transparent calc(100% - 11px), #000 calc(100% - 10px));
    mask: radial-gradient(farthest-side, transparent calc(100% - 11px), #000 calc(100% - 10px));
  }

  .btn-primary {
    width: 230px;
    height: 54px;
    line-height: 54px;
    font-size: 18px;
  }

  .theme-dark .stage {
    width: 100%;
  }

  .page.index-page.theme-dark {
    gap: 14px;
    padding-top: 20px;
    padding-bottom: 8px;
  }

  .theme-dark .hero {
    margin-top: 42px;
  }

  .theme-dark .preview-card {
    max-width: 340px;
    min-height: 180px;
    padding: 28px 26px;
    gap: 16px;
  }

  .theme-dark .preview-card__word {
    font-size: 44px;
  }

  .theme-dark .preview-card__phonetic {
    font-size: 14px;
  }

  .theme-dark .preview-card__bar {
    height: 180px;
    width: 10px;
  }

  .theme-dark .preview-card__bar-glow {
    width: 10px;
  }
}
</style>
