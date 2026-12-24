<template>
  <view class="result-badge" :class="result === 'wrong' ? 'result-badge--wrong' : 'result-badge--correct'">
    <text class="result-badge__text">{{ result === 'wrong' ? '不认识' : '认识' }}</text>
  </view>
</template>

<script setup>
defineProps({
  result: {
    type: String,
    default: 'correct'
  }
})
</script>

<style>
.result-badge {
  flex: none;
  padding: 2px 10px;
  border-radius: var(--radius-pill);
}

.result-badge--correct {
  background: var(--bg-tint);
}

.result-badge--wrong {
  background: var(--danger-bg);
}

.result-badge__text {
  font-size: 11px;
  font-weight: 400;
  color: var(--success);
}

.result-badge--wrong .result-badge__text {
  color: var(--danger);
}
</style>
