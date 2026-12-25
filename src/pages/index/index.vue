<template>
  <view class="page index-page" :class="themeClass">
    <!-- 背景层：浅色淡蓝白天空→水面波纹；深色深夜冰湖+冰山剪影。纯 CSS 双端兼容 -->
    <view class="scene" aria-hidden="true">
      <view class="scene__sky"></view>
      <view class="scene__water"></view>

      <!-- 浅色：水面柔光反光与轻波纹 -->
      <view class="scene__glint scene__glint--1"></view>
      <view class="scene__glint scene__glint--2"></view>
      <view class="scene__wave scene__wave--1"></view>
      <view class="scene__wave scene__wave--2"></view>
      <view class="scene__wave scene__wave--3"></view>

      <!-- 深色：夜空暗圆、冰山剪影与湖面倒影 -->
      <view class="scene__halo"></view>
      <view class="scene__iceberg scene__iceberg--main">
        <view class="scene__iceberg-face"></view>
      </view>
      <view class="scene__iceberg scene__iceberg--left"></view>
      <view class="scene__iceberg scene__iceberg--right"></view>
      <view class="scene__reflection scene__reflection--1"></view>
      <view class="scene__reflection scene__reflection--2"></view>
      <view class="scene__reflection scene__reflection--3"></view>

      <!-- 少量透明气泡与星光（不堆雪花） -->
      <view class="scene__bubble scene__bubble--1 bubble"></view>
      <view class="scene__bubble scene__bubble--2 bubble"></view>
      <view class="scene__bubble scene__bubble--3 bubble"></view>
      <view class="scene__bubble scene__bubble--4 bubble"></view>
      <view class="scene__sparkle scene__sparkle--1 sparkle anim-twinkle"></view>
      <view class="scene__sparkle scene__sparkle--2 sparkle anim-twinkle"></view>
      <view class="scene__sparkle scene__sparkle--3 sparkle anim-twinkle"></view>
      <view class="scene__sparkle scene__sparkle--4 sparkle anim-twinkle"></view>
    </view>

    <!-- 右上角仅保留太阳/月亮主题切换，H5 首页无深色导航条与重复标题 -->
    <view class="top-bar">
      <theme-toggle />
    </view>

    <!-- 顶部居中：图1 圆形冰山封面（浅色）+ 干净两行标题（对齐图2/图3） -->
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
      <text class="hero__title">Words beneath the surface</text>
      <text class="hero__motto-cn">每一个单词，都藏着一座冰山</text>
    </view>

    <!-- 中间宽幅玻璃单词卡：浅色左文右环 / 深色居中文字 + 右侧竖向发光进度 -->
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

const { themeClass } = useTheme()

// 正式封面图素材（图1 圆形冰山 WORDS 封面），留空则回退内置 CSS 水面
const coverImage = '/static/cover/words-isle.jpg'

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

// 深色竖向发光进度：保底 24% 中央柔光段对齐图3，真实进度更高时随之增长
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
 * 首页视觉：严格对齐图2（浅色）/ 图3（深色）
 * 桌面端最大宽度按参考图比例居中，移动端单列居中，一屏一个重点
 * ============================================================ */
.page.index-page {
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  gap: 28px;
  overflow: hidden;
  min-height: 100vh;
  padding: 64px var(--space-page) 26px;
}

.index-page::after {
  display: none;
}

/* ---------- 背景场景 ---------- */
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

.scene__sky {
  position: absolute;
  left: 0;
  right: 0;
  top: 0;
  height: 72%;
  background: linear-gradient(180deg, var(--bg-sky) 0%, var(--bg-page) 100%);
}

.scene__water {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0;
  height: 28%;
  background: linear-gradient(180deg, var(--water-top) 0%, var(--water-bottom) 100%);
}

/* 浅色：水平柔光反光 */
.scene__glint {
  position: absolute;
  left: 50%;
  width: 68%;
  height: 1px;
  transform: translateX(-50%);
  background: linear-gradient(90deg, transparent 0%, var(--water-line) 50%, transparent 100%);
  opacity: 0.7;
}

.scene__glint--1 { bottom: 21%; }
.scene__glint--2 { bottom: 14%; width: 82%; opacity: 0.45; }

.scene__wave {
  position: absolute;
  left: -25%;
  width: 150%;
  border-radius: 50%;
  border-top: 1px solid var(--water-line);
  opacity: 0.6;
}

.scene__wave--1 {
  height: 80px;
  bottom: 16%;
  animation: wave-drift 16s ease-in-out infinite;
}

.scene__wave--2 {
  height: 104px;
  bottom: 4%;
  opacity: 0.45;
  animation: wave-drift 20s ease-in-out infinite reverse;
}

.scene__wave--3 {
  height: 60px;
  bottom: 24%;
  opacity: 0.35;
  animation: wave-drift 14s ease-in-out infinite;
}

/* 深色专属：暗夜光晕、冰山剪影与湖面倒影（浅色隐藏） */
.scene__halo,
.scene__iceberg,
.scene__reflection {
  display: none;
}

.scene__bubble--1 { width: 16px; height: 16px; left: 10%; top: 30%; animation-delay: 0s; }
.scene__bubble--2 { width: 9px; height: 9px; right: 11%; top: 22%; animation-delay: 1.4s; }
.scene__bubble--3 { width: 12px; height: 12px; right: 13%; bottom: 20%; animation-delay: 2.8s; }
.scene__bubble--4 { width: 7px; height: 7px; left: 16%; bottom: 27%; animation-delay: 2s; }

.scene__sparkle--1 { left: 16%; top: 24%; animation-delay: 0s; }
.scene__sparkle--2 { right: 15%; top: 36%; animation-delay: 1s; }
.scene__sparkle--3 { left: 20%; bottom: 24%; animation-delay: 1.8s; }
.scene__sparkle--4 { right: 22%; bottom: 30%; animation-delay: 0.6s; }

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
  width: 84px;
  height: 84px;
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

.hero__title {
  margin-top: 14px;
  font-size: 25px;
  font-weight: 600;
  color: var(--text-primary);
  letter-spacing: 0.2px;
  line-height: 1.3;
}

.hero__motto-cn {
  margin-top: 6px;
  font-size: 12px;
  font-weight: 400;
  color: var(--text-secondary);
  letter-spacing: 0.6px;
  line-height: 1.5;
}

/* ---------- 中间玻璃单词卡 ---------- */
.stage {
  width: 100%;
  display: flex;
  justify-content: center;
}

.preview-card {
  width: 100%;
  background: var(--bg-card);
  border-radius: var(--radius-card);
  border: 0.5px solid var(--glass-border);
  padding: 24px 22px;
  display: flex;
  align-items: center;
  gap: 14px;
  min-height: 150px;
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
  color: var(--text-primary);
  line-height: 1.2;
  word-break: break-word;
}

.preview-card__phonetic {
  font-size: 13px;
  font-weight: 400;
  color: var(--text-hint);
  line-height: 1.4;
}

.preview-card__meaning {
  font-size: 15px;
  font-weight: 400;
  color: var(--text-primary);
  line-height: 1.5;
}

.preview-card__example {
  font-size: 13px;
  font-weight: 400;
  color: var(--text-secondary);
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
  gap: 14px;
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
 * 深色首页：严格对齐图3（深夜冰湖 / 冰山剪影 / 发光玻璃卡 / 竖向发光进度）
 * ============================================================ */
.theme-dark .scene__sky {
  background: linear-gradient(180deg, var(--bg-sky) 0%, var(--bg-page) 100%);
}

.theme-dark .scene__water {
  height: 36%;
  background: linear-gradient(180deg, var(--water-top) 0%, var(--water-bottom) 100%);
}

.theme-dark .scene__glint,
.theme-dark .scene__wave {
  display: none;
}

.theme-dark .scene__halo {
  display: block;
  position: absolute;
  left: 50%;
  top: -200px;
  width: 420px;
  height: 420px;
  transform: translateX(-50%);
  border-radius: 50%;
  background: radial-gradient(circle at 50% 52%, #0D1826 0%, #121F30 68%, rgba(18, 31, 48, 0) 70%);
}

.theme-dark .scene__iceberg {
  display: block;
  position: absolute;
  background: linear-gradient(135deg, #DCEBF9 0%, #A9C8E4 52%, #729AC0 100%);
}

.theme-dark .scene__iceberg--main {
  left: 50%;
  top: 7%;
  width: 230px;
  height: 128px;
  transform: translateX(-50%);
  clip-path: polygon(50% 0%, 58% 12%, 66% 32%, 84% 68%, 100% 90%, 86% 100%, 14% 100%, 0% 90%, 20% 62%, 38% 24%);
  opacity: 0.48;
}

.theme-dark .scene__iceberg-face {
  position: absolute;
  left: 50%;
  top: 0;
  width: 50%;
  height: 100%;
  background: linear-gradient(160deg, rgba(255, 255, 255, 0.55) 0%, rgba(255, 255, 255, 0) 88%);
  clip-path: polygon(0 0, 16% 32%, 68% 68%, 100% 90%, 72% 100%, 0 100%);
}

.theme-dark .scene__iceberg--left {
  left: -4%;
  top: 57%;
  width: 150px;
  height: 58px;
  clip-path: polygon(42% 0%, 100% 78%, 84% 100%, 10% 100%, 0% 78%);
  opacity: 0.30;
}

.theme-dark .scene__iceberg--right {
  right: -4%;
  top: 58%;
  width: 160px;
  height: 54px;
  clip-path: polygon(55% 0%, 100% 82%, 92% 100%, 14% 100%, 0% 82%);
  opacity: 0.30;
}

.theme-dark .scene__reflection {
  display: block;
  position: absolute;
  left: 50%;
  width: 72%;
  height: 1px;
  transform: translateX(-50%);
  background: linear-gradient(90deg, transparent 0%, var(--water-line) 50%, transparent 100%);
  opacity: 0.5;
}

.theme-dark .scene__reflection--1 { bottom: 23%; }
.theme-dark .scene__reflection--2 { bottom: 17%; width: 56%; opacity: 0.35; }
.theme-dark .scene__reflection--3 { bottom: 11%; width: 80%; opacity: 0.25; }

/* 深色下隐藏圆形封面，由背景大冰山剪影承接图3顶部视觉 */
.theme-dark .hero__cover {
  display: none;
}

.theme-dark .hero__title {
  margin-top: 0;
  font-size: 24px;
  font-weight: 500;
  color: #F1F7FE;
  letter-spacing: 0.3px;
  text-shadow: 0 2px 14px rgba(10, 20, 34, 0.65), 0 0 18px rgba(166, 205, 242, 0.18);
}

.theme-dark .hero__motto-cn {
  color: rgba(205, 226, 246, 0.78);
  text-shadow: 0 1px 10px rgba(10, 20, 34, 0.72);
}

/* 深色玻璃卡：居中文字 + 冰蓝亮边内微光 */
.theme-dark .preview-card {
  background: rgba(34, 54, 78, 0.60);
  border: 1px solid rgba(166, 205, 242, 0.42);
  box-shadow: 0 10px 30px rgba(8, 20, 36, 0.36), 0 0 22px rgba(166, 205, 242, 0.16), inset 0 1px 0 rgba(230, 244, 255, 0.24);
  padding: 24px 28px;
  min-height: 158px;
  text-align: center;
}

.theme-dark .preview-card__body {
  align-items: center;
  gap: 6px;
}

.theme-dark .preview-card__head {
  justify-content: center;
}

.theme-dark .preview-card__word {
  font-size: 38px;
  font-weight: 500;
  color: #F4F9FF;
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
 * 桌面端：场景全幅铺开（淡蓝白天空→水面 / 深夜冰湖），内容按图2比例居中
 * ============================================================ */
@media (min-width: 520px) {
  .page.index-page {
    max-width: none;
    padding: 32px 24px 16px;
    gap: 26px;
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

  .hero__title {
    margin-top: 14px;
    font-size: 34px;
  }

  .hero__motto-cn {
    margin-top: 6px;
    font-size: 15px;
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

  .theme-dark .scene__halo {
    top: -250px;
    width: 480px;
    height: 480px;
  }

  .theme-dark .scene__iceberg--main {
    top: 0;
    width: 250px;
    height: 118px;
    opacity: 0.45;
  }

  .theme-dark .hero__title {
    font-size: 32px;
  }

  .theme-dark .preview-card {
    max-width: 340px;
    min-height: 180px;
    padding: 28px 34px;
  }

  .theme-dark .preview-card__word {
    font-size: 44px;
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
