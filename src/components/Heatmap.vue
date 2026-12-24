<template>
  <view class="heatmap">
    <view class="heatmap__head">
      <view class="heatmap__spacer"></view>
      <view class="heatmap__weekdays">
        <text class="heatmap__weekday" v-for="(label, index) in weekdays" :key="index">{{ label }}</text>
      </view>
    </view>

    <view class="heatmap__row" v-for="(row, rowIndex) in rows" :key="rowIndex">
      <text class="heatmap__row-label">{{ rowLabels[rowIndex] }}</text>
      <view class="heatmap__cells">
        <view
          class="heatmap__cell"
          v-for="cell in row"
          :key="cell.dayKey"
          :class="[
            'heatmap__cell--l' + cell.level,
            cell.isToday ? 'heatmap__cell--today' : ''
          ]"
        ></view>
      </view>
    </view>

    <view class="heatmap__legend">
      <text class="heatmap__legend-text">少</text>
      <view class="heatmap__legend-box heatmap__cell--l0"></view>
      <view class="heatmap__legend-box heatmap__cell--l1"></view>
      <view class="heatmap__legend-box heatmap__cell--l2"></view>
      <view class="heatmap__legend-box heatmap__cell--l3"></view>
      <text class="heatmap__legend-text">多</text>
      <text class="heatmap__legend-note">按当日学习词数</text>
    </view>
  </view>
</template>

<script setup>
import { computed } from 'vue'
import { heatLevel, weekdayLabel } from '../utils/format.js'

const props = defineProps({
  summaries: {
    type: Array,
    default: () => []
  },
  todayKey: {
    type: String,
    default: ''
  }
})

const cells = computed(() => {
  return (props.summaries || []).map((summary) => ({
    dayKey: summary.dayKey,
    level: heatLevel(summary.totalCount),
    isToday: summary.dayKey === props.todayKey
  }))
})

const rows = computed(() => {
  const list = cells.value
  const result = []
  for (let i = 0; i < 28; i += 7) {
    const slice = list.slice(i, i + 7)
    if (slice.length === 7) result.push(slice)
  }
  return result.length ? result : [list]
})

const weekdays = computed(() => {
  const first = rows.value[0] || []
  return first.map((cell) => weekdayLabel(cell.dayKey))
})

const rowLabels = ['4周前', '3周前', '上周', '本周']
</script>

<style>
.heatmap {
  width: 100%;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.heatmap__head,
.heatmap__row {
  display: flex;
  align-items: center;
  gap: 8px;
}

.heatmap__spacer,
.heatmap__row-label {
  width: 32px;
  flex: none;
}

.heatmap__row-label {
  font-size: 11px;
  font-weight: 400;
  color: var(--text-hint);
}

.heatmap__weekdays,
.heatmap__cells {
  flex: 1;
  display: flex;
  gap: 6px;
}

.heatmap__weekday {
  flex: 1;
  text-align: center;
  font-size: 11px;
  font-weight: 400;
  color: var(--text-hint);
}

.heatmap__cell {
  flex: 1;
  height: 26px;
  border-radius: 6px;
  border: 0.5px solid var(--border);
}

.heatmap__cell--l0 {
  background: var(--bg-tint-soft);
}

.heatmap__cell--l1 {
  background: var(--accent-soft);
  border-color: transparent;
}

.heatmap__cell--l2 {
  background: var(--accent-cyan);
  border-color: transparent;
}

.heatmap__cell--l3 {
  background: var(--accent);
  border-color: transparent;
}

.heatmap__cell--today {
  border: 1px solid var(--accent-deep);
}

.heatmap__legend {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-top: 6px;
}

.heatmap__legend-text {
  font-size: 11px;
  font-weight: 400;
  color: var(--text-hint);
}

.heatmap__legend-box {
  width: 12px;
  height: 12px;
  border-radius: 4px;
  border: 0.5px solid var(--border);
}

.heatmap__legend-note {
  margin-left: auto;
  font-size: 11px;
  font-weight: 400;
  color: var(--text-hint);
}
</style>
