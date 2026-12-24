<template>
  <view class="empty-state">
    <text class="empty-state__title">{{ title }}</text>
    <text class="empty-state__desc" v-if="desc">{{ desc }}</text>
    <button
      v-if="actionText"
      class="empty-state__action"
      hover-class="empty-state__action--active"
      @click="$emit('action')"
    >{{ actionText }}</button>
  </view>
</template>

<script setup>
defineProps({
  title: {
    type: String,
    default: '暂无内容'
  },
  desc: {
    type: String,
    default: ''
  },
  actionText: {
    type: String,
    default: ''
  }
})

defineEmits(['action'])
</script>

<style>
.empty-state {
  padding: 56px 24px;
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  background: var(--bg-card);
  border-radius: var(--radius-card);
  border: 0.5px solid var(--glass-border);
  box-shadow: var(--shadow-card);
  animation: float-up var(--motion-normal) ease-out both;
}

.empty-state__title {
  font-size: 16px;
  font-weight: 500;
  color: var(--text-primary);
}

.empty-state__desc {
  margin-top: 8px;
  font-size: 12px;
  font-weight: 400;
  color: var(--text-secondary);
  line-height: 1.6;
}

.empty-state__action {
  margin-top: 24px;
  min-width: 160px;
  height: 44px;
  line-height: 44px;
  padding: 0 20px;
  background: var(--accent);
  color: var(--text-on-accent);
  border: none;
  border-radius: var(--radius-btn);
  font-size: 15px;
  font-weight: 500;
}

.empty-state__action::after {
  border: none;
}

.empty-state__action {
  transition: background var(--motion-fast) ease;
}

.empty-state__action--active {
  background: var(--accent-deep);
}
</style>
