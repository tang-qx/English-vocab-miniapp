<template>
  <view class="page records-page" :class="themeClass">
    <view class="records-page__title">
      <view class="records-page__heading">
        <text class="page-title">学习记录</text>
        <text class="page-subtitle">按天回看每一次学习</text>
      </view>
      <theme-toggle />
    </view>

    <scroll-view class="day-picker" scroll-x :show-scrollbar="false">
      <view class="day-picker__inner">
        <button
          class="day-pill"
          v-for="item in dayOptions"
          :key="item.dayKey"
          :class="item.dayKey === selectedDay ? 'day-pill--active' : ''"
          hover-class="day-pill--hover"
          @click="selectDay(item.dayKey)"
        >
          <text class="day-pill__label">{{ item.label }}</text>
          <text class="day-pill__date">{{ item.date }}</text>
        </button>
      </view>
    </scroll-view>

    <view class="records-summary" v-if="records.length">
      <text>共 {{ records.length }} 条 · 认识 {{ correctCount }} · 不认识 {{ wrongCount }}</text>
    </view>

    <view class="record-list" v-if="records.length">
      <view class="record-item" v-for="item in records" :key="item.id">
        <view class="record-item__meta">
          <text class="record-item__time">{{ formatTime(item.timestamp) }}</text>
          <result-badge :result="item.result" />
          <text class="record-item__duration">{{ formatDurationSeconds(item.durationMs) }}</text>
        </view>
        <text class="record-item__content">{{ item.content }}</text>
      </view>
    </view>

    <empty-state
      v-else
      title="这一天还没有学习记录"
      desc="开始第一个词吧，记录会在这里出现"
      action-text="去学习"
      @action="goStudy"
    />
  </view>
</template>

<script setup>
import { computed, ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import ResultBadge from '../../components/ResultBadge.vue'
import EmptyState from '../../components/EmptyState.vue'
import ThemeToggle from '../../components/ThemeToggle.vue'
import * as repository from '../../storage/repository.js'
import { addDays, formatDayLabel, formatDurationSeconds, formatTime, localToday, relativeDayLabel } from '../../utils/format.js'
import { useTheme } from '../../utils/theme.js'

const { themeClass } = useTheme()

const today = localToday()
const selectedDay = ref(today)
const records = ref([])

const dayOptions = Array.from({ length: 7 }, (_, index) => {
  const dayKey = addDays(today, -(6 - index))
  return {
    dayKey,
    label: relativeDayLabel(dayKey),
    date: formatDayLabel(dayKey)
  }
})

const correctCount = computed(() => records.value.filter((r) => r.result === 'correct').length)
const wrongCount = computed(() => records.value.filter((r) => r.result === 'wrong').length)

function loadDay() {
  records.value = repository.getRecordsByDay(selectedDay.value) || []
}

function selectDay(dayKey) {
  selectedDay.value = dayKey
  loadDay()
}

onShow(loadDay)

function goStudy() {
  uni.switchTab({ url: '/pages/index/index' })
}
</script>

<style>
.records-page {
  display: flex;
  flex-direction: column;
  gap: var(--space-gap);
}

.records-page__title {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  padding-top: 4px;
}

.records-page__heading {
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

.day-picker {
  width: 100%;
  white-space: nowrap;
}

.day-picker__inner {
  display: flex;
  gap: 8px;
}

.day-pill {
  flex: none;
  min-width: 68px;
  height: 58px;
  padding: 8px 10px;
  margin: 0;
  background: var(--bg-card);
  border: 0.5px solid var(--glass-border);
  border-radius: var(--radius-btn);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 2px;
  transition: background var(--motion-fast) ease;
}

.day-pill::after {
  border: none;
}

.day-pill--active {
  background: var(--bg-tint);
  border-color: var(--accent);
}

.day-pill--hover {
  background: var(--bg-tint-soft);
}

.day-pill__label {
  font-size: 13px;
  font-weight: 500;
  color: var(--text-primary);
  line-height: 1.3;
}

.day-pill--active .day-pill__label {
  color: var(--accent-deep);
}

.day-pill__date {
  font-size: 11px;
  font-weight: 400;
  color: var(--text-hint);
  line-height: 1.3;
}

.records-summary {
  padding: 4px 2px;
  font-size: 12px;
  font-weight: 400;
  color: var(--text-secondary);
}

.record-list {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.record-item {
  background: var(--bg-card);
  border-radius: var(--radius-card);
  border: 0.5px solid var(--glass-border);
  box-shadow: var(--shadow-card);
  padding: 18px var(--space-card);
  display: flex;
  flex-direction: column;
  gap: 12px;
  animation: float-up var(--motion-fast) ease-out both;
}

.record-item__meta {
  display: flex;
  align-items: center;
  gap: 10px;
}

.record-item__time {
  font-size: 12px;
  font-weight: 400;
  color: var(--text-secondary);
}

.record-item__duration {
  margin-left: auto;
  font-size: 12px;
  font-weight: 400;
  color: var(--text-hint);
}

.record-item__content {
  font-size: 15px;
  font-weight: 400;
  color: var(--text-primary);
  line-height: 1.6;
}
</style>
