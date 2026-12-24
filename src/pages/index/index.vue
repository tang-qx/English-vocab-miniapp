<template>
  <view class="page index-page" :class="themeClass">
    <!-- 背景层：淡蓝白水面 + 极淡波纹 / 少量气泡星光（纯 CSS，双端兼容） -->
    <view class="scene" aria-hidden="true">
      <view class="scene__sky"></view>
      <view class="scene__water"></view>
      <view class="scene__moon"></view>
      <view class="scene__wave scene__wave--1"></view>
      <view class="scene__wave scene__wave--2"></view>
      <view class="scene__wave scene__wave--3"></view>
      <view class="scene__bubble scene__bubble--1"></view>
      <view class="scene__bubble scene__bubble--2"></view>
      <view class="scene__bubble scene__bubble--3"></view>
      <view class="scene__sparkle scene__sparkle--1 anim-twinkle"></view>
      <view class="scene__sparkle scene__sparkle--2 anim-twinkle"></view>
      <view class="scene__sparkle scene__sparkle--3 anim-twinkle"></view>
    </view>

    <!-- 右上角仅保留主题切换按钮，不重复导航标题 -->
    <view class="top-bar">
      <theme-toggle />
    </view>

    <!-- 顶部居中：圆形冰山封面 + 标题与氛围句 -->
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

      <text class="hero__title">词落屿</text>
      <text class="hero__en">Words on the Isle</text>
      <text class="hero__motto">Words beneath the surface.</text>
      <text class="hero__motto-cn">每一个单词，都藏着一座冰山</text>
    </view>

    <!-- 中间大玻璃单词卡：左侧示例词 + 右侧环形进度 -->
    <view class="preview-card card-shadow anim-float-up">
      <view class="preview-card__body">
        <text class="preview-card__word">{{ previewWord.word }}</text>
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

    <!-- 底部：开始学习按钮 + 今日学习记录小玻璃卡 -->
    <view class="index-page__footer anim-float-up">
      <button
        class="btn-primary"
        :class="{ 'btn-primary--disabled': !hasPlan }"
        :disabled="!hasPlan"
        hover-class="btn-primary--active"
        @click="startStudy"
      >{{ hasPlan ? '开始学习' : '今日已完成' }}</button>

      <view class="today-card card-shadow">
        <view class="today-card__head">
          <text class="today-card__title">今日学习记录</text>
          <text class="today-card__date">{{ todayLabel }}</text>
        </view>
        <view v-if="todayRecords.length" class="today-card__list">
          <view class="today-card__row" v-for="item in todayRecords.slice(-3)" :key="item.timestamp">
            <text class="today-card__time">{{ formatTime(item.timestamp) }}</text>
            <text class="today-card__content">{{ item.content }}</text>
            <text class="today-card__result" :class="item.result === 'correct' ? 'today-card__result--ok' : 'today-card__result--no'">{{ item.result === 'correct' ? '已掌握' : '待巩固' }}</text>
          </view>
        </view>
        <view v-else class="today-card__empty">
          <view class="today-card__empty-icon"></view>
          <text class="today-card__empty-text">今天还没有学习记录，开始第一个词吧</text>
        </view>
        <view class="today-card__foot">
          <text>今日 {{ todayNewCount }} 新词 · {{ dueCount }} 待复习</text>
          <text>已掌握 {{ masteredCount }} / {{ vocabTotal }}</text>
        </view>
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
import { formatTime, localNowIso } from '../../utils/format.js'
import { setPendingSession } from '../../utils/sessionBus.js'
import { useTheme } from '../../utils/theme.js'

const { themeClass } = useTheme()

// 正式封面图素材（图1 圆形冰山 WORDS 封面），留空则回退内置 CSS 水面
const coverImage = '/static/cover/words-isle.jpg'

const progressMap = ref({})
const records = ref([])
const today = localToday()
const vocabTotal = vocab.length

const todayLabel = computed(() => {
  const parts = today.split('-')
  return `${Number(parts[1])}月${Number(parts[2])}日`
})

const currentPlan = computed(() => planSession({
  vocab,
  progressMap: progressMap.value,
  today
}))

const todayNewCount = computed(() => currentPlan.value.newWords.length)
const hasPlan = computed(() => currentPlan.value.newWords.length + currentPlan.value.reviewWords.length > 0)

const dueCount = computed(() => Object.values(progressMap.value).filter((p) => isDue(p, today)).length)
const masteredCount = computed(() => Object.values(progressMap.value).filter((p) => p && p.stage >= 5).length)
const islePercent = computed(() => vocabTotal ? Math.min(100, Math.round((masteredCount.value / vocabTotal) * 100)) : 0)

const ringGradient = computed(() => {
  const deg = Math.round((islePercent.value / 100) * 360)
  return `conic-gradient(from -90deg, var(--accent) 0deg, var(--accent) ${deg}deg, var(--ring-track) ${deg}deg, var(--ring-track) 360deg)`
})

// 首页示例词固定为 balance（优先取词库真实数据，严格对齐参考图文案）
const previewWord = computed(() => {
  const entry = vocab.find((w) => w.word === 'balance')
  if (entry) {
    return {
      word: entry.word,
      meaning: 'n. 平衡；余额',
      example: 'You must keep a balance.'
    }
  }
  return { word: 'balance', meaning: 'n. 平衡；余额', example: 'You must keep a balance.' }
})

const todayRecords = computed(() => repository.getRecordsByDay(today) || [])

function refresh() {
  progressMap.value = repository.getAllProgress() || {}
  records.value = repository.getAllRecords() || []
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
  min-height: 100vh;
}

/* 首页使用独立水面场景，关闭通用底部弧装饰避免叠加 */
.index-page::after {
  display: none;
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

.scene__sky {
  position: absolute;
  left: 0;
  right: 0;
  top: 0;
  height: 62%;
  background: linear-gradient(180deg, var(--bg-sky) 0%, var(--bg-page) 100%);
}

.scene__water {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0;
  height: 38%;
  background: linear-gradient(180deg, var(--water-top) 0%, var(--water-bottom) 100%);
}

/* 深色模式顶部暗月/冰山剪影，浅色模式隐藏 */
.scene__moon {
  display: none;
}

.scene__wave {
  position: absolute;
  left: -25%;
  width: 150%;
  border-radius: 50%;
  border-top: 1px solid var(--water-line);
  opacity: 0.7;
}

.scene__wave--1 {
  height: 90px;
  bottom: 42px;
  opacity: 0.8;
  animation: wave-drift 15s ease-in-out infinite;
}

.scene__wave--2 {
  height: 110px;
  bottom: 10px;
  opacity: 0.5;
  animation: wave-drift 19s ease-in-out infinite reverse;
}

.scene__wave--3 {
  height: 66px;
  bottom: 74px;
  opacity: 0.45;
  animation: wave-drift 13s ease-in-out infinite;
}

.scene__bubble--1 {
  width: 16px;
  height: 16px;
  left: 12%;
  top: 32%;
  animation-delay: 0s;
}

.scene__bubble--2 {
  width: 9px;
  height: 9px;
  right: 12%;
  top: 24%;
  animation-delay: 1.4s;
}

.scene__bubble--3 {
  width: 12px;
  height: 12px;
  right: 15%;
  bottom: 22%;
  animation-delay: 2.8s;
}

.scene__sparkle--1 { left: 14%; top: 20%; animation-delay: 0s; }
.scene__sparkle--2 { right: 14%; top: 38%; animation-delay: 1s; }
.scene__sparkle--3 { left: 22%; bottom: 26%; animation-delay: 1.8s; }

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
  justify-content: flex-end;
  padding-top: calc(var(--status-bar-height, 0px) + 6px);
}

.hero {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding-top: 4px;
  text-align: center;
}

.hero__cover {
  width: 96px;
  height: 96px;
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

.hero__title {
  margin-top: 16px;
  font-size: 26px;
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
  margin-top: 10px;
  font-size: 18px;
  font-weight: 500;
  color: var(--text-primary);
  letter-spacing: 0.3px;
}

.hero__motto-cn {
  margin-top: 6px;
  font-size: 12px;
  font-weight: 400;
  color: var(--text-secondary);
  letter-spacing: 0.5px;
}

/* 中间大玻璃单词卡 + 右侧环形进度 */
.preview-card {
  width: 100%;
  background: var(--bg-card);
  border-radius: var(--radius-card);
  border: 0.5px solid var(--glass-border);
  padding: 28px 22px;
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
  gap: 8px;
}

.preview-card__word {
  font-size: 32px;
  font-weight: 500;
  color: var(--text-primary);
  line-height: 1.25;
  word-break: break-word;
}

.preview-card__meaning {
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
  width: 82px;
  height: 82px;
  border-radius: 50%;
  background-color: var(--ring-track);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: var(--glow);
}

.preview-card__ring-inner {
  width: 64px;
  height: 64px;
  border-radius: 50%;
  background: var(--bg-card-strong);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 1px;
}

.preview-card__ring-num {
  font-size: 17px;
  font-weight: 500;
  color: var(--accent-deep);
  line-height: 1.2;
}

.preview-card__ring-unit {
  font-size: 10px;
  font-weight: 400;
}

.preview-card__ring-label {
  font-size: 10px;
  font-weight: 400;
  color: var(--text-hint);
}

/* 底部开始学习按钮 + 今日学习记录小玻璃卡 */
.index-page__footer {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 14px;
  padding-bottom: 20px;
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

.today-card {
  width: 100%;
  background: var(--bg-card);
  border-radius: var(--radius-card);
  border: 0.5px solid var(--glass-border);
  padding: 16px 18px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.today-card__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.today-card__title {
  font-size: 13px;
  font-weight: 500;
  color: var(--text-primary);
}

.today-card__date {
  font-size: 11px;
  font-weight: 400;
  color: var(--text-hint);
}

.today-card__list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.today-card__row {
  display: flex;
  align-items: center;
  gap: 10px;
  padding-top: 8px;
  border-top: 0.5px solid var(--border);
}

.today-card__time {
  flex: none;
  font-size: 11px;
  color: var(--text-hint);
}

.today-card__content {
  flex: 1;
  min-width: 0;
  font-size: 12px;
  color: var(--text-primary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.today-card__result {
  flex: none;
  font-size: 11px;
  padding: 2px 8px;
  border-radius: var(--radius-pill);
}

.today-card__result--ok {
  color: var(--accent-deep);
  background: var(--bg-tint);
}

.today-card__result--no {
  color: var(--danger);
  background: var(--danger-bg);
}

.today-card__empty {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 6px 0;
}

.today-card__empty-icon {
  flex: none;
  width: 22px;
  height: 22px;
  border-radius: 50%;
  border: 1px solid var(--water-line);
  background: var(--bg-tint-soft);
}

.today-card__empty-text {
  font-size: 12px;
  color: var(--text-secondary);
}

.today-card__foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-top: 8px;
  border-top: 0.5px solid var(--border);
  font-size: 11px;
  color: var(--text-hint);
}
</style>
