<template>
  <view class="page index-page" :class="themeClass">
    <!-- 顶部导航：右上角主题切换 -->
    <view class="top-bar">
      <text class="top-bar__brand">词落屿</text>
      <theme-toggle />
    </view>

    <!-- 圆形冰山封面（图1素材）+ 品牌标题与氛围句 -->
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
          <view class="hero__star hero__star--3 anim-twinkle"></view>
          <view class="hero__star hero__star--4 anim-twinkle"></view>
        </view>
      </view>

      <text class="hero__title">词落屿</text>
      <text class="hero__en">Words on the Isle</text>
      <text class="hero__motto">Words beneath the surface.</text>
      <text class="hero__motto-cn">每一个单词，都藏着一座小岛。</text>

      <view class="hero__streak">
        <text class="hero__streak-num">{{ streak }}</text>
        <text class="hero__streak-label">连续学习天 · {{ greeting }}</text>
      </view>
    </view>

    <view class="stat-row anim-float-up">
      <view class="stat-card card-shadow">
        <text class="stat-card__num">{{ todayNewCount }}</text>
        <text class="stat-card__label">今日新词</text>
        <text class="stat-card__note" v-if="todayLearned > 0">已学 {{ todayLearned }}</text>
      </view>
      <view class="stat-card card-shadow">
        <text class="stat-card__num">{{ dueCount }}</text>
        <text class="stat-card__label">待复习</text>
      </view>
      <view class="stat-card card-shadow">
        <text class="stat-card__num">{{ masteredCount }}</text>
        <text class="stat-card__label">已掌握</text>
      </view>
    </view>

    <view class="index-page__section anim-float-up">
      <text class="section-title">小岛进度</text>
      <view class="plan-card card-shadow">
        <text class="plan-card__line" v-if="hasPlan">今日计划：{{ planNewCount }} 个新词 · {{ planReviewCount }} 个复习词</text>
        <text class="plan-card__line" v-else>今天没有待学内容，明天再来吧</text>
        <text class="plan-card__note">先学新词，再复习到期旧词，答错的词明日重现</text>
        <view class="isle-progress">
          <view class="isle-progress__track">
            <view class="isle-progress__fill" :style="{ width: islePercent + '%' }"></view>
          </view>
          <text class="isle-progress__label">已点亮 {{ masteredCount }} / {{ vocabTotal }} 座词岛</text>
        </view>
      </view>
    </view>

    <view class="index-page__footer">
      <button
        class="btn-primary"
        :class="{ 'btn-primary--disabled': !hasPlan }"
        :disabled="!hasPlan"
        hover-class="btn-primary--active"
        @click="startStudy"
      >{{ hasPlan ? '开始今日学习' : '今日已完成' }}</button>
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
  padding-top: 4px;
  text-align: center;
}

.hero__cover {
  width: 188px;
  height: 188px;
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
  border: 1px solid var(--ripple-line);
  transform: translate(-50%, -50%);
}

.hero__ripple--outer {
  width: 132px;
  height: 132px;
  opacity: 0.55;
}

.hero__ripple--mid {
  width: 92px;
  height: 92px;
  opacity: 0.7;
}

.hero__ripple--inner {
  width: 52px;
  height: 52px;
  opacity: 0.9;
}

.hero__star {
  position: absolute;
  border-radius: 50%;
  background: var(--star-color);
  box-shadow: var(--glow);
}

.hero__star--1 {
  width: 6px;
  height: 6px;
  left: 38px;
  top: 46px;
  animation-delay: 0s;
}

.hero__star--2 {
  width: 4px;
  height: 4px;
  right: 42px;
  top: 62px;
  animation-delay: 0.6s;
}

.hero__star--3 {
  width: 5px;
  height: 5px;
  left: 58px;
  bottom: 44px;
  animation-delay: 1.2s;
}

.hero__star--4 {
  width: 3px;
  height: 3px;
  right: 56px;
  bottom: 50px;
  animation-delay: 1.8s;
}

.hero__title {
  margin-top: 20px;
  font-size: 28px;
  font-weight: 500;
  color: var(--text-primary);
  letter-spacing: 3px;
  line-height: 1.3;
}

.hero__en {
  margin-top: 6px;
  font-size: 12px;
  font-weight: 400;
  color: var(--accent-deep);
  letter-spacing: 1.5px;
}

.hero__motto {
  margin-top: 10px;
  font-size: 13px;
  font-weight: 400;
  color: var(--text-secondary);
  letter-spacing: 0.4px;
}

.hero__motto-cn {
  margin-top: 4px;
  font-size: 12px;
  font-weight: 400;
  color: var(--text-hint);
  letter-spacing: 0.5px;
}

.hero__streak {
  margin-top: 16px;
  padding: 6px 16px;
  background: var(--bg-tint);
  border: 0.5px solid var(--glass-border);
  border-radius: var(--radius-pill);
  display: flex;
  align-items: baseline;
  gap: 6px;
}

.hero__streak-num {
  font-size: 18px;
  font-weight: 500;
  color: var(--accent-deep);
  line-height: 1.2;
}

.hero__streak-label {
  font-size: 11px;
  font-weight: 400;
  color: var(--text-secondary);
}

.stat-row {
  display: flex;
  gap: 10px;
}

.stat-card {
  flex: 1;
  min-width: 0;
  background: var(--bg-card);
  border-radius: var(--radius-card);
  border: 0.5px solid var(--glass-border);
  padding: 16px 12px;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.stat-card__num {
  font-size: 24px;
  font-weight: 500;
  color: var(--accent-deep);
  line-height: 1.3;
}

.stat-card__label {
  margin-top: 6px;
  font-size: 12px;
  font-weight: 400;
  color: var(--text-primary);
}

.stat-card__note {
  margin-top: 2px;
  font-size: 11px;
  font-weight: 400;
  color: var(--text-hint);
}

.index-page__section {
  display: flex;
  flex-direction: column;
  gap: var(--space-gap);
}

.section-title {
  font-size: 16px;
  font-weight: 500;
  color: var(--text-primary);
}

.plan-card {
  background: var(--bg-card);
  border-radius: var(--radius-card);
  border: 0.5px solid var(--glass-border);
  padding: var(--space-card);
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.plan-card__line {
  font-size: 15px;
  font-weight: 400;
  color: var(--text-primary);
}

.plan-card__note {
  font-size: 12px;
  font-weight: 400;
  color: var(--text-secondary);
}

.isle-progress {
  margin-top: 10px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.isle-progress__track {
  width: 100%;
  height: 6px;
  border-radius: var(--radius-pill);
  background: var(--bg-tint);
  overflow: hidden;
}

.isle-progress__fill {
  height: 100%;
  border-radius: var(--radius-pill);
  background: var(--accent);
  box-shadow: var(--glow);
  transition: width var(--motion-normal) ease;
}

.isle-progress__label {
  font-size: 11px;
  font-weight: 400;
  color: var(--text-hint);
}

.index-page__footer {
  margin-top: auto;
  padding-top: 12px;
  padding-bottom: 20px;
}

.btn-primary {
  width: 100%;
  height: 48px;
  line-height: 48px;
  padding: 0 20px;
  background: var(--accent);
  color: var(--text-on-accent);
  border: none;
  border-radius: var(--radius-btn);
  font-size: 15px;
  font-weight: 500;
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
</style>
