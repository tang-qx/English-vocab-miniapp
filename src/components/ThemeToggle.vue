<template>
  <button
    class="theme-toggle"
    :class="{ 'theme-toggle--active': active }"
    hover-class="theme-toggle--active"
    :aria-label="isDark ? '切换到浅色主题' : '切换到深色主题'"
    @click="onToggle"
  >
    <view class="theme-toggle__icon" :class="isDark ? 'theme-toggle__icon--sun' : 'theme-toggle__icon--moon'"></view>
  </button>
</template>

<script setup>
import { ref } from 'vue'
import { useTheme } from '../utils/theme.js'

const { isDark, toggleTheme } = useTheme()
const active = ref(false)

function onToggle() {
  active.value = true
  toggleTheme()
  setTimeout(() => { active.value = false }, 200)
}
</script>

<style>
.theme-toggle {
  flex: none;
  width: 36px;
  height: 36px;
  padding: 0;
  margin: 0;
  border: 0.5px solid var(--glass-border);
  border-radius: 50%;
  background: var(--bg-card);
  box-shadow: var(--shadow-card);
  display: flex;
  align-items: center;
  justify-content: center;
  transition: opacity var(--motion-fast) ease, transform var(--motion-fast) ease;
}

.theme-toggle::after {
  border: none;
}

.theme-toggle--active {
  opacity: 0.82;
  transform: scale(0.96);
}

/* 月牙：实心圆 + 同卡片强色遮罩圆偏右上切出弧 */
.theme-toggle__icon {
  position: relative;
  width: 16px;
  height: 16px;
  border-radius: 50%;
}

.theme-toggle__icon--moon {
  background: var(--text-primary);
  overflow: hidden;
}

.theme-toggle__icon--moon::after {
  content: '';
  position: absolute;
  width: 14px;
  height: 14px;
  top: -3px;
  right: -4px;
  border-radius: 50%;
  background: var(--bg-card-strong);
}

/* 太阳：浅冰蓝圆 + 少量柔光 */
.theme-toggle__icon--sun {
  width: 12px;
  height: 12px;
  background: var(--accent);
  box-shadow: 0 0 0 3px rgba(166, 205, 242, 0.22), 0 0 12px rgba(166, 205, 242, 0.55);
}
</style>
