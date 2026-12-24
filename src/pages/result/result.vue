<template>
  <view class="page result-page" :class="themeClass">
    <view class="result-page__top">
      <text class="top-bar__brand">词落屿</text>
      <theme-toggle />
    </view>
    <empty-state
      v-if="!session"
      title="暂无结算结果"
      desc="会话数据已过期，返回首页重新开始吧"
      action-text="返回首页"
      @action="goHome"
    />

    <template v-else>
      <view class="result-hero">
        <text class="result-hero__label">本次正确率</text>
        <text class="result-hero__accuracy">{{ accuracyPercent }}%</text>
        <text class="result-hero__sub">共完成 {{ totalCount }} 个词</text>
      </view>

      <view class="metric-row">
        <view class="metric-card">
          <text class="metric-card__value">{{ formatDuration(durationMs) }}</text>
          <text class="metric-card__label">总耗时</text>
        </view>
        <view class="metric-card">
          <text class="metric-card__value">{{ newCount }}</text>
          <text class="metric-card__label">新词</text>
        </view>
        <view class="metric-card">
          <text class="metric-card__value">{{ reviewCount }}</text>
          <text class="metric-card__label">复习</text>
        </view>
      </view>

      <view class="result-section">
        <text class="section-title">答错词</text>
        <view class="wrong-card" v-if="wrongRecords.length">
          <text class="wrong-card__tip">这些词答错了，明日重现</text>
          <view class="wrong-item" v-for="item in wrongRecords" :key="item.id || item.wordId">
            <view class="wrong-item__info">
              <text class="wrong-item__word">{{ item.word }}</text>
              <text class="wrong-item__content">{{ item.content }}</text>
            </view>
            <text class="wrong-item__tag">明日重现</text>
          </view>
        </view>
        <view class="all-correct-card" v-else>
          <text class="all-correct-card__text">全部答对，保持得很好</text>
        </view>
      </view>

      <view class="result-page__footer">
        <button class="btn-primary" hover-class="btn-primary--active" @click="goHome">返回首页</button>
      </view>
    </template>
  </view>
</template>

<script setup>
import { computed, ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import EmptyState from '../../components/EmptyState.vue'
import ThemeToggle from '../../components/ThemeToggle.vue'
import * as repository from '../../storage/repository.js'
import { formatDuration } from '../../utils/format.js'
import { getResultSummary } from '../../utils/sessionBus.js'
import { useTheme } from '../../utils/theme.js'

const { themeClass } = useTheme()

const session = ref(null)

const accuracyPercent = computed(() => Math.round((session.value?.accuracy || 0) * 100))
const durationMs = computed(() => session.value?.durationMs || 0)
const newCount = computed(() => session.value?.newCount || 0)
const reviewCount = computed(() => session.value?.reviewCount || 0)
const totalCount = computed(() => newCount.value + reviewCount.value)
const wrongRecords = computed(() => {
  const records = session.value?.records || []
  return records.filter((r) => r && r.result === 'wrong')
})

onShow(() => {
  session.value = getResultSummary() || repository.getMeta().lastSession || null
})

function goHome() {
  uni.reLaunch({ url: '/pages/index/index' })
}
</script>

<style>
.result-page {
  display: flex;
  flex-direction: column;
  gap: var(--space-section);
}

.result-page__top {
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

.result-hero {
  background: var(--bg-card);
  border-radius: var(--radius-card);
  border: 0.5px solid var(--glass-border);
  box-shadow: var(--shadow-card);
  padding: 36px var(--space-card);
  display: flex;
  flex-direction: column;
  align-items: center;
  animation: float-up var(--motion-normal) ease-out both;
}

.result-hero__label {
  font-size: 12px;
  font-weight: 400;
  color: var(--text-secondary);
}

.result-hero__accuracy {
  margin-top: 8px;
  font-size: 40px;
  font-weight: 500;
  color: var(--accent-deep);
  line-height: 1.2;
}

.result-hero__sub {
  margin-top: 8px;
  font-size: 12px;
  font-weight: 400;
  color: var(--text-hint);
}

.metric-row {
  display: flex;
  gap: 10px;
}

.metric-card {
  flex: 1;
  min-width: 0;
  background: var(--bg-card);
  border-radius: var(--radius-card);
  border: 0.5px solid var(--glass-border);
  box-shadow: var(--shadow-card);
  padding: 16px 10px;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.metric-card__value {
  font-size: 18px;
  font-weight: 500;
  color: var(--text-primary);
  line-height: 1.4;
  text-align: center;
}

.metric-card__label {
  margin-top: 4px;
  font-size: 12px;
  font-weight: 400;
  color: var(--text-secondary);
}

.result-section {
  display: flex;
  flex-direction: column;
  gap: var(--space-gap);
}

.section-title {
  font-size: 16px;
  font-weight: 500;
  color: var(--text-primary);
}

.wrong-card,
.all-correct-card {
  background: var(--bg-card);
  border-radius: var(--radius-card);
  border: 0.5px solid var(--glass-border);
  box-shadow: var(--shadow-card);
  padding: var(--space-card);
}

.wrong-card__tip {
  display: block;
  font-size: 12px;
  font-weight: 400;
  color: var(--text-secondary);
  margin-bottom: 12px;
}

.wrong-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 12px 0;
  border-top: 0.5px solid var(--border);
}

.wrong-item__info {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.wrong-item__word {
  font-size: 15px;
  font-weight: 500;
  color: var(--text-primary);
}

.wrong-item__content {
  font-size: 12px;
  font-weight: 400;
  color: var(--text-secondary);
  line-height: 1.5;
}

.wrong-item__tag {
  flex: none;
  background: var(--danger-bg);
  color: var(--danger);
  border-radius: var(--radius-pill);
  padding: 3px 10px;
  font-size: 11px;
  font-weight: 400;
}

.all-correct-card__text {
  font-size: 14px;
  font-weight: 400;
  color: var(--accent-deep);
}

.result-page__footer {
  margin-top: auto;
  padding-top: 12px;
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

.btn-primary {
  box-shadow: var(--shadow-card);
  transition: background var(--motion-fast) ease;
}

.btn-primary--active {
  background: var(--accent-deep);
}
</style>
