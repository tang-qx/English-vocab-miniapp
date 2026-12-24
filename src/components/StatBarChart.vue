<template>
  <view class="bar-chart">
    <view class="bar-chart__plot">
      <view class="bar-chart__col" v-for="item in bars" :key="item.dayKey">
        <text class="bar-chart__value">{{ item.totalCount > 0 ? item.totalCount : '' }}</text>
        <view
          class="bar-chart__bar"
          :class="item.isToday ? 'bar-chart__bar--today' : ''"
          :style="{ height: item.height + 'px' }"
        ></view>
      </view>
    </view>
    <view class="bar-chart__axis">
      <view class="bar-chart__col" v-for="item in bars" :key="item.dayKey">
        <text
          class="bar-chart__label"
          :class="item.isToday ? 'bar-chart__label--today' : ''"
        >{{ item.label }}</text>
      </view>
    </view>
  </view>
</template>

<script setup>
import { computed } from 'vue'
import { formatDayLabel } from '../utils/format.js'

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

const bars = computed(() => {
  const list = props.summaries || []
  const maxCount = Math.max(1, ...list.map((s) => Number(s.totalCount) || 0))
  return list.map((summary) => {
    const count = Number(summary.totalCount) || 0
    return {
      dayKey: summary.dayKey,
      label: formatDayLabel(summary.dayKey),
      totalCount: count,
      isToday: summary.dayKey === props.todayKey,
      height: count > 0 ? Math.max(6, Math.round((count / maxCount) * 120)) : 0
    }
  })
})
</script>

<style>
.bar-chart {
  width: 100%;
  display: flex;
  flex-direction: column;
}

.bar-chart__plot {
  height: 150px;
  display: flex;
  align-items: flex-end;
  border-bottom: 0.5px solid var(--border);
}

.bar-chart__axis {
  display: flex;
  padding-top: 8px;
}

.bar-chart__col {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: flex-end;
  gap: 6px;
}

.bar-chart__plot .bar-chart__col {
  height: 100%;
}

.bar-chart__value {
  height: 16px;
  font-size: 12px;
  font-weight: 400;
  color: var(--text-secondary);
  line-height: 16px;
}

.bar-chart__bar {
  width: 22px;
  min-height: 0;
  border-radius: 6px 6px 0 0;
  background: var(--accent);
  transition: height var(--motion-normal) ease;
}

.bar-chart__bar--today {
  background: var(--accent-deep);
}

.bar-chart__label {
  font-size: 11px;
  font-weight: 400;
  color: var(--text-hint);
}

.bar-chart__label--today {
  color: var(--accent-deep);
}
</style>
