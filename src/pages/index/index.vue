<template>
  <view class="page index-page">
    <!-- 圆形冰蓝水面/星光封面：coverImage 留空时使用内置 CSS 水面星光；填入图片路径即可替换 -->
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
      <text class="hero__tagline">Words under the surface</text>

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
      <text class="section-title">今日进度</text>
      <view class="plan-card card-shadow">
        <text class="plan-card__line" v-if="hasPlan">今日计划：{{ planNewCount }} 个新词 · {{ planReviewCount }} 个复习词</text>
        <text class="plan-card__line" v-else>今天没有待学内容，明天再来吧</text>
        <text class="plan-card__note">先学新词，再复习到期旧词，答错的词明日重现</text>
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
import vocab from '../../data/index.js'
import { isDue, localToday } from '../../engine/srs.js'
import { planSession } from '../../engine/session.js'
import * as repository from '../../storage/repository.js'
import { localNowIso, streakFromRecords } from '../../utils/format.js'
import { setPendingSession } from '../../utils/sessionBus.js'

// 预留可替换封面图路径：填入如 '/static/cover.png' 即启用自定义封面，留空使用内置冰蓝水面星光
const coverImage = ''

const progressMap = ref({})
const records = ref([])
const todayLearned = ref(0)
const today = localToday()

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

.hero {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding-top: 12px;
  text-align: center;
}

.hero__cover {
  width: 176px;
  height: 176px;
  border-radius: 50%;
  overflow: hidden;
  box-shadow: var(--shadow-card);
  border: 1px solid rgba(187, 221, 247, 0.7);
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
  background: radial-gradient(circle at 50% 38%, #FFFFFF 0%, #E7F1FC 48%, #BBDDF7 100%);
}

.hero__ripple {
  position: absolute;
  left: 50%;
  top: 50%;
  border-radius: 50%;
  border: 1px solid rgba(255, 255, 255, 0.8);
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
  background: #FFFFFF;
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
  font-size: 26px;
  font-weight: 500;
  color: var(--text-primary);
  letter-spacing: 2px;
  line-height: 1.3;
}

.hero__tagline {
  margin-top: 4px;
  font-size: 12px;
  font-weight: 400;
  color: var(--text-secondary);
  letter-spacing: 0.5px;
}

.hero__streak {
  margin-top: 14px;
  padding: 6px 16px;
  background: var(--bg-tint);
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
  border: 0.5px solid var(--border);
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
  border: 0.5px solid var(--border);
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
  background: var(--accent-soft);
  color: var(--text-primary);
  box-shadow: none;
}
</style>
