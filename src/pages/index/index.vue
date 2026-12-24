<template>
  <view class="page index-page">
    <view class="index-page__header">
      <view>
        <text class="index-page__title">{{ greeting }}</text>
        <text class="index-page__subtitle">{{ headerHint }}</text>
      </view>
      <view class="index-page__streak">
        <text class="index-page__streak-num">{{ streak }}</text>
        <text class="index-page__streak-label">连续学习天</text>
      </view>
    </view>

    <view class="stat-row">
      <view class="stat-card">
        <text class="stat-card__num">{{ todayNewCount }}</text>
        <text class="stat-card__label">今日新词</text>
        <text class="stat-card__note" v-if="todayLearned > 0">已学 {{ todayLearned }}</text>
      </view>
      <view class="stat-card">
        <text class="stat-card__num">{{ dueCount }}</text>
        <text class="stat-card__label">待复习</text>
      </view>
      <view class="stat-card">
        <text class="stat-card__num">{{ masteredCount }}</text>
        <text class="stat-card__label">已掌握</text>
      </view>
    </view>

    <view class="index-page__section">
      <text class="section-title">开始学习</text>
      <view class="plan-card">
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

const headerHint = computed(() => {
  return hasPlan.value ? '今天也来记几个词吧' : '今天的词汇已复习完毕'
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

.index-page__header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  padding-top: 8px;
}

.index-page__title {
  display: block;
  font-size: 22px;
  font-weight: 500;
  color: var(--text-primary);
  line-height: 1.4;
}

.index-page__subtitle {
  display: block;
  margin-top: 6px;
  font-size: 12px;
  font-weight: 400;
  color: var(--text-secondary);
}

.index-page__streak {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  flex: none;
}

.index-page__streak-num {
  font-size: 32px;
  font-weight: 500;
  color: var(--accent);
  line-height: 1.2;
}

.index-page__streak-label {
  margin-top: 2px;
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
  color: var(--accent);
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
  padding-top: 24px;
  padding-bottom: 24px;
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
}

.btn-primary::after {
  border: none;
}

.btn-primary--active {
  opacity: 0.88;
}

.btn-primary--disabled {
  background: var(--accent-soft);
  color: var(--text-on-accent);
}
</style>
