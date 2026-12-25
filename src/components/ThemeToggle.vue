<template>
  <button
    class="theme-toggle"
    :class="{ 'theme-toggle--active': active, 'theme-toggle--dark': isDark }"
    hover-class="theme-toggle--active"
    :aria-label="isDark ? '切换到浅色主题' : '切换到深色主题'"
    @click="onToggle"
  >
    <!-- H5：实心太阳（带 8 道清晰光芒）/ 实心弯月，一眼可辨 -->
    <!-- #ifdef H5 -->
    <svg v-if="!isDark" class="theme-toggle__svg" viewBox="0 0 24 24" aria-hidden="true">
      <circle cx="12" cy="12" r="5" fill="currentColor" />
      <g stroke="currentColor" stroke-width="2.4" stroke-linecap="round">
        <line x1="12" y1="1.6" x2="12" y2="4.2" />
        <line x1="12" y1="19.8" x2="12" y2="22.4" />
        <line x1="1.6" y1="12" x2="4.2" y2="12" />
        <line x1="19.8" y1="12" x2="22.4" y2="12" />
        <line x1="4.6" y1="4.6" x2="6.4" y2="6.4" />
        <line x1="17.6" y1="17.6" x2="19.4" y2="19.4" />
        <line x1="19.4" y1="4.6" x2="17.6" y2="6.4" />
        <line x1="6.4" y1="17.6" x2="4.6" y2="19.4" />
      </g>
    </svg>
    <svg v-else class="theme-toggle__svg" viewBox="0 0 24 24" aria-hidden="true">
      <path
        d="M20.8 15.2A9 9 0 0 1 8.8 3.2a9 9 0 1 0 12 12Z"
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
// H5 与小程序统一使用根目录绝对路径，避免组件内相对路径被解析成 components/static/...
const iconPrefix = '/static/theme/'

function onToggle() {
  active.value = true
  toggleTheme()
  setTimeout(() => { active.value = false }, 200)
}
</script>

<style>
.theme-toggle {
  flex: none;
  width: 44px;
  height: 44px;
  padding: 0;
  margin: 0;
  border: 1px solid rgba(255, 255, 255, 0.92);
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.86);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  color: #183C63;
  box-shadow: 0 4px 14px rgba(127, 179, 232, 0.20);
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

.theme-toggle__svg,
.theme-toggle__img {
  width: 24px;
  height: 24px;
  display: block;
}

/* 深色：冰白弯月 + 半透明冰蓝玻璃底
   组件 wxss 不支持标签/属性选择器（如 html[data-theme]），改为由模板绑定 .theme-toggle--dark 类 */
.theme-toggle--dark {
  border-color: rgba(178, 216, 248, 0.44);
  background: rgba(166, 205, 242, 0.18);
  color: #EAF6FF;
  box-shadow: 0 4px 16px rgba(6, 16, 30, 0.30), 0 0 12px rgba(166, 205, 242, 0.18);
}
</style>
