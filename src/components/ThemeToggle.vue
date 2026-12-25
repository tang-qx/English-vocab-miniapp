<template>
  <button
    class="theme-toggle"
    :class="{ 'theme-toggle--active': active }"
    hover-class="theme-toggle--active"
    :aria-label="isDark ? '切换到浅色主题' : '切换到深色主题'"
    @click="onToggle"
  >
    <!-- H5：清晰 SVG 太阳（带光芒）/ 弯月 -->
    <!-- #ifdef H5 -->
    <svg v-if="!isDark" class="theme-toggle__svg" viewBox="0 0 24 24" aria-hidden="true">
      <circle cx="12" cy="12" r="4.6" fill="none" stroke="currentColor" stroke-width="1.9" />
      <g stroke="currentColor" stroke-width="1.9" stroke-linecap="round">
        <line x1="12" y1="1.8" x2="12" y2="4.2" />
        <line x1="12" y1="19.8" x2="12" y2="22.2" />
        <line x1="1.8" y1="12" x2="4.2" y2="12" />
        <line x1="19.8" y1="12" x2="22.2" y2="12" />
        <line x1="4.8" y1="4.8" x2="6.5" y2="6.5" />
        <line x1="17.5" y1="17.5" x2="19.2" y2="19.2" />
        <line x1="19.2" y1="4.8" x2="17.5" y2="6.5" />
        <line x1="6.5" y1="17.5" x2="4.8" y2="19.2" />
      </g>
    </svg>
    <svg v-else class="theme-toggle__svg" viewBox="0 0 24 24" aria-hidden="true">
      <path
        d="M20.4 14.8A8.6 8.6 0 0 1 9.2 3.6a8.6 8.6 0 1 0 11.2 11.2Z"
        fill="currentColor"
      />
    </svg>
    <!-- #endif -->

    <!-- 小程序：同造型高清 PNG（WXSS 不支持内联 SVG） -->
    <!-- #ifndef H5 -->
    <image
      class="theme-toggle__img"
      :src="isDark ? `${iconPrefix}moon.png` : `${iconPrefix}sun.png`"
      mode="aspectFit"
    />
    <!-- #endif -->
  </button>
</template>

<script setup>
import { ref } from 'vue'
import { useTheme } from '../utils/theme.js'

const { isDark, toggleTheme } = useTheme()
const active = ref(false)
// #ifdef H5
const iconPrefix = '/static/theme/'
// #endif
// #ifndef H5
const iconPrefix = 'static/theme/'
// #endif

function onToggle() {
  active.value = true
  toggleTheme()
  setTimeout(() => { active.value = false }, 200)
}
</script>

<style>
.theme-toggle {
  flex: none;
  width: 42px;
  height: 42px;
  padding: 0;
  margin: 0;
  border: 1px solid var(--glass-border);
  border-radius: 50%;
  background: var(--bg-card);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  color: var(--text-primary);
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

.theme-toggle__svg {
  width: 22px;
  height: 22px;
  display: block;
}

.theme-toggle__img {
  width: 22px;
  height: 22px;
  display: block;
}
</style>
