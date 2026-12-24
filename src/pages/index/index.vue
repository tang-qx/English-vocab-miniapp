<template>
  <view class="page index-page" :class="themeClass">
    <!-- 背景层：淡蓝白水面波纹 + 少量气泡与星光（纯 CSS，双端兼容） -->
    <view class="scene" aria-hidden="true">
      <view class="scene__glow"></view>
      <view class="water-ripple scene__ripple scene__ripple--1"></view>
      <view class="water-ripple scene__ripple scene__ripple--2"></view>
      <view class="water-ripple scene__ripple scene__ripple--3"></view>
      <view class="bubble scene__bubble scene__bubble--1"></view>
      <view class="bubble scene__bubble scene__bubble--2"></view>
      <view class="bubble scene__bubble scene__bubble--3"></view>
      <view class="sparkle scene__sparkle scene__sparkle--1 anim-twinkle"></view>
      <view class="sparkle scene__sparkle scene__sparkle--2 anim-twinkle"></view>
      <view class="sparkle scene__sparkle scene__sparkle--3 anim-twinkle"></view>
    </view>

    <!-- 顶部导航：右上角太阳/月亮切换 -->
    <view class="top-bar">
      <text class="top-bar__brand">词落屿</text>
      <theme-toggle />
    </view>

    <!-- 居中圆形封面 + 品牌标题与氛围句 -->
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
          <view class="hero__star hero__star--1 anim-twinkle"></view>
          <view class="hero__star hero__star--2 anim-twinkle"></view>
        </view>
      </view>

      <text class="hero__title">词落屿</text>
      <text class="hero__en">Words on the Isle</text>
      <text class="hero__motto">Words beneath the surface.</text>
      <text class="hero__motto-cn">每一个单词，都藏着一座冰山</text>

      <view class="hero__streak">
        <text class="hero__streak-num">{{ streak }}</text>
        <text class="hero__streak-label">连续学习天 · {{ greeting }}</text>
      </view>
    </view>

    <!-- 中间大玻璃单词卡 + 右侧环形进度（真实词库示例词） -->
    <view class="preview-card card-shadow anim-float-up">
      <view class="preview-card__body">
        <text class="preview-card__word">{{ previewWord.word }}</text>
        <text class="preview-card__phonetic" v-if="previewWord.phonetic">{{ previewWord.phonetic }}</text>
        <text class="preview-card__meaning">{{ previewWord.meaning }}</text>
        <text class="preview-card__example" v-if="previewWord.example">{{ previewWord.example }}</text>
      </view>
      <view class="preview-card__ring" :style="{ backgroundImage: ringGradient }">
        <view class="preview-card__ring-inner">
          <text class="preview-card__ring-num">{{ islePercent }}<text class="preview-card__ring-unit">%</text></text>
          <text class="preview-card__ring-label">已点亮</text>
        </view>
      </view>
    </view>

    <!-- 底部开始学习按钮 + 今日进度 -->
    <view class="index-page__footer anim-float-up">
      <button
        class="btn-primary"
        :class="{ 'btn-primary--disabled': !hasPlan }"
        :disabled="!hasPlan"
        hover-class="btn-primary--active"
        @click="startStudy"
      >{{ hasPlan ? '开始学习' : '今日已完成' }}</button>
      <text class="footer-progress">今日 {{ todayNewCount }} 新词 · {{ dueCount }} 待复习 · 已掌握 {{ masteredCount }} / {{ vocabTotal }}</text>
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
import { localNowIso, streakFromRecords } from '../../utils/format.js'
import { setPendingSession } from '../../utils/sessionBus.js'
import { useTheme } from '../../utils/theme.js'

const { themeClass } = useTheme()

// 正式封面图素材（图1 圆形冰山 WORDS 封面），留空则回退内置 CSS 水面星光
const coverImage = '/static/cover/words-isle.jpg'

const progressMap = ref({})
const records = ref([])
const todayLearned = ref(0)
const today = localToday()
const vocabTotal = vocab.length

const greeting = computed(() => {
  const hour = new Date().getHours()
  if (hour < 11) return '早上好'
  if (hour < 18) return '下午好'
  return '晚上好'
})

const streak = computed(() => streakFromRecords(records.value))

const currentPlan = computed(() => planSession({
  vocab,
  progressMap: progressMap.value,
  today
}))

const todayNewCount = computed(() => currentPlan.value.newWords.length)
const planNewCount = computed(() => currentPlan.value.newWords.length)
const planReviewCount = computed(() => currentPlan.value.reviewWords.length)
const hasPlan = computed(() => planNewCount.value + planReviewCount.value > 0)

const dueCount = computed(() => {
  return Object.values(progressMap.value).filter((p) => isDue(p, today)).length
})

const masteredCount = computed(() => {
  return Object.values(progressMap.value).filter((p) => p && p.stage >= 5).length
})

const islePercent = computed(() => {
  return vocabTotal ? Math.min(100, Math.round((masteredCount.value / vocabTotal) * 100)) : 0
})

// 环形进度渐变（0–360deg，完整字符串避免小程序行内变量兼容问题）
const ringGradient = computed(() => {
  const deg = Math.round((islePercent.value / 100) * 360)
  return `conic-gradient(from -90deg, var(--accent) 0deg, var(--accent) ${deg}deg, var(--ring-track) ${deg}deg, var(--ring-track) 360deg)`
})

// 大玻璃卡展示真实词库示例词（今日首个待学词，若无则取词库首词）
const previewWord = computed(() => {
  return currentPlan.value.newWords[0]
    || currentPlan.value.reviewWords[0]
    || vocab[0]
    || { word: 'balance', phonetic: '', meaning: '', example: '' }
})

function refresh() {
  progressMap.value = repository.getAllProgress() || {}
  records.value = repository.getAllRecords() || []
  todayLearned.value = repository.getDailySummary(today)?.newCount || 0
}

onShow(refresh)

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
.index-page {
  display: flex;
  flex-direction: column;
  gap: var(--space-section);
  justify-content: space-between;
  overflow: hidden;
}

/* 背景装饰层：不遮挡内容 */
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

.scene__glow {
  position: absolute;
  left: 50%;
  top: 120px;
  width: 320px;
  height: 320px;
  transform: translateX(-50%);
  border-radius: 50%;
  background: radial-gradient(circle, var(--bg-tint-soft) 0%, transparent 70%);
}

.scene__ripple {
  left: 50%;
  transform: translateX(-50%);
}

.scene__ripple--1 {
  width: 130%;
  height: 76px;
  bottom: 46px;
  opacity: 0.85;
  animation: wave-drift 13s ease-in-out infinite;
}

.scene__ripple--2 {
  width: 150%;
  height: 96px;
  bottom: 18px;
  opacity: 0.55;
  animation: wave-drift 17s ease-in-out infinite reverse;
}

.scene__ripple--3 {
  width: 110%;
  height: 56px;
  bottom: 78px;
  opacity: 0.45;
  animation: wave-drift 11s ease-in-out infinite;
}

.scene__bubble--1 {
  width: 18px;
  height: 18px;
  left: 11%;
  top: 34%;
  animation-delay: 0s;
}

.scene__bubble--2 {
  width: 10px;
  height: 10px;
  right: 13%;
  top: 26%;
  animation-delay: 1.5s;
}

.scene__bubble--3 {
  width: 14px;
  height: 14px;
  right: 16%;
  bottom: 24%;
  animation-delay: 3s;
}

.scene__sparkle--1 {
  left: 16%;
  top: 22%;
  animation-delay: 0s;
}

.scene__sparkle--2 {
  right: 17%;
  top: 40%;
  animation-delay: 1s;
}

.scene__sparkle--3 {
  left: 24%;
  bottom: 28%;
  animation-delay: 1.8s;
}

.top-bar,
.hero,
.preview-card,
.index-page__footer {
  position: relative;
  z-index: 1;
}

.top-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-top: 4px;
}

.top-bar__brand {
  font-size: 13px;
  font-weight: 500;
  color: var(--text-hint);
  letter-spacing: 2px;
}

.hero {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding-top: 6px;
  text-align: center;
}

.hero__cover {
  width: 104px;
  height: 104px;
  border-radius: 50%;
  overflow: hidden;
  box-shadow: var(--shadow-card), var(--glow);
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

.hero__star {
  position: absolute;
  border-radius: 50%;
  background: var(--star-color);
  box-shadow: var(--glow);
}

.hero__star--1 { width: 5px; height: 5px; left: 20px; top: 24px; }
.hero__star--2 { width: 4px; height: 4px; right: 22px; bottom: 28px; animation-delay: 1s; }

.hero__title {
  margin-top: 18px;
  font-size: 28px;
  font-weight: 500;
  color: var(--text-primary);
  letter-spacing: 3px;
  line-height: 1.3;
}

.hero__en {
  margin-top: 4px;
  font-size: 11px;
  font-weight: 400;
  color: var(--accent-deep);
  letter-spacing: 2px;
}

.hero__motto {
  margin-top: 12px;
  font-size: 15px;
  font-weight: 400;
  color: var(--text-primary);
  letter-spacing: 0.3px;
}

.hero__motto-cn {
  margin-top: 4px;
  font-size: 12px;
  font-weight: 400;
  color: var(--text-secondary);
  letter-spacing: 0.5px;
}

.hero__streak {
  margin-top: 16px;
  padding: 5px 15px;
  background: var(--bg-tint);
  border: 0.5px solid var(--glass-border);
  border-radius: var(--radius-pill);
  display: flex;
  align-items: baseline;
  gap: 6px;
}

.hero__streak-num {
  font-size: 17px;
  font-weight: 500;
  color: var(--accent-deep);
  line-height: 1.2;
}

.hero__streak-label {
  font-size: 11px;
  font-weight: 400;
  color: var(--text-secondary);
}

/* 中间大玻璃单词卡 + 右侧环形进度 */
.preview-card {
  background: var(--bg-card);
  border-radius: var(--radius-card);
  border: 0.5px solid var(--glass-border);
  padding: 28px 22px;
  display: flex;
  align-items: center;
  gap: 14px;
  min-height: 154px;
}

.preview-card__body {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.preview-card__word {
  font-size: 32px;
  font-weight: 500;
  color: var(--text-primary);
  line-height: 1.25;
  word-break: break-word;
}

.preview-card__phonetic {
  font-size: 13px;
  font-weight: 400;
  color: var(--text-secondary);
}

.preview-card__meaning {
  margin-top: 4px;
  font-size: 14px;
  font-weight: 400;
  color: var(--text-primary);
  line-height: 1.5;
}

.preview-card__example {
  font-size: 12px;
  font-weight: 400;
  color: var(--text-secondary);
  line-height: 1.5;
}

.preview-card__ring {
  flex: none;
  width: 86px;
  height: 86px;
  border-radius: 50%;
  background-color: var(--ring-track); /* 兜底：不支持 conic-gradient 时显示完整浅环 */
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: var(--glow);
}

.preview-card__ring-inner {
  width: 68px;
  height: 68px;
  border-radius: 50%;
  background: var(--bg-card-strong);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 1px;
}

.preview-card__ring-num {
  font-size: 18px;
  font-weight: 500;
  color: var(--accent-deep);
  line-height: 1.2;
}

.preview-card__ring-unit {
  font-size: 11px;
  font-weight: 400;
}

.preview-card__ring-label {
  font-size: 10px;
  font-weight: 400;
  color: var(--text-hint);
}

/* 底部开始学习按钮 + 今日进度 */
.index-page__footer {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 14px;
  padding-bottom: 24px;
}

.btn-primary {
  width: 220px;
  height: 52px;
  line-height: 52px;
  padding: 0 28px;
  background: var(--accent);
  color: var(--text-on-accent);
  border: none;
  border-radius: var(--radius-btn);
  font-size: 16px;
  font-weight: 500;
  letter-spacing: 1px;
  box-shadow: var(--shadow-card);
  transition: background var(--motion-fast) ease;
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

.footer-progress {
  font-size: 11px;
  font-weight: 400;
  color: var(--text-hint);
  letter-spacing: 0.3px;
}
</style>
