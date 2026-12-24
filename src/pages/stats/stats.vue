<template>
  <view class="page stats-page" :class="themeClass">
    <view class="stats-page__title">
      <view class="stats-page__heading">
        <text class="page-title">学习统计</text>
        <text class="page-subtitle">每一天的积累都看得见</text>
      </view>
      <theme-toggle />
    </view>

    <view class="panel">
      <text class="panel__title">近 7 天学习词数</text>
      <stat-bar-chart :summaries="summaries7" :today-key="today" />
    </view>

    <view class="panel">
      <text class="panel__title">近 28 天热力图</text>
      <heatmap :summaries="summaries28" :today-key="today" />
    </view>

    <view class="panel">
      <text class="panel__title">累计数据</text>
      <view class="total-grid">
        <view class="total-item">
          <text class="total-item__value">{{ learnedWordCount }}</text>
          <text class="total-item__label">累计学会词数</text>
        </view>
        <view class="total-item">
          <text class="total-item__value">{{ totalCount }}</text>
          <text class="total-item__label">总学习次数</text>
        </view>
        <view class="total-item">
          <text class="total-item__value">{{ totalDurationText }}</text>
          <text class="total-item__label">总时长</text>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { computed, ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import StatBarChart from '../../components/StatBarChart.vue'
import Heatmap from '../../components/Heatmap.vue'
import ThemeToggle from '../../components/ThemeToggle.vue'
import * as repository from '../../storage/repository.js'
import { formatDuration, localToday } from '../../utils/format.js'
import { useTheme } from '../../utils/theme.js'

const { themeClass } = useTheme()

const today = localToday()
const summaries7 = ref([])
const summaries28 = ref([])
const learnedWordCount = ref(0)
const totalCount = ref(0)
const totalDurationMs = ref(0)

const totalDurationText = computed(() => formatDuration(totalDurationMs.value))

function refresh() {
  summaries7.value = repository.getDailySummaries(7) || []
  summaries28.value = repository.getDailySummaries(28) || []
  const progressMap = repository.getAllProgress() || {}
  learnedWordCount.value = Object.keys(progressMap).length
  const records = repository.getAllRecords() || []
  totalCount.value = records.length
  totalDurationMs.value = records.reduce((sum, record) => sum + (Number(record.durationMs) || 0), 0)
}

onShow(refresh)
</script>

<style>
.stats-page {
  display: flex;
  flex-direction: column;
  gap: var(--space-gap);
}

.stats-page__title {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  padding-top: 4px;
  margin-bottom: 6px;
}

.stats-page__heading {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.page-title {
  font-size: 22px;
  font-weight: 500;
  color: var(--text-primary);
}

.page-subtitle {
  font-size: 12px;
  font-weight: 400;
  color: var(--text-secondary);
}

.panel {
  background: var(--bg-card);
  border-radius: var(--radius-card);
  border: 0.5px solid var(--glass-border);
  box-shadow: var(--shadow-card);
  padding: var(--space-card);
  display: flex;
  flex-direction: column;
  gap: 18px;
  animation: float-up var(--motion-normal) ease-out both;
}

.panel__title {
  font-size: 16px;
  font-weight: 500;
  color: var(--text-primary);
}

.total-grid {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.total-item {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  padding-bottom: 12px;
  border-bottom: 0.5px solid var(--border);
}

.total-item:last-child {
  padding-bottom: 0;
  border-bottom: none;
}

.total-item__value {
  font-size: 24px;
  font-weight: 500;
  color: var(--accent-deep);
}

.total-item__label {
  font-size: 13px;
  font-weight: 400;
  color: var(--text-secondary);
}
</style>
