<template>
  <button
    class="pronounce-btn"
    :class="[{ 'pronounce-btn--dark': isDark, 'pronounce-btn--sm': small }]"
    hover-class="pronounce-btn--hover"
    :aria-label="label"
    @click.stop="onTap"
  >
    <!-- H5：内联 SVG，跟随主题文字色 -->
    <!-- #ifdef H5 -->
    <svg class="pronounce-btn__svg" viewBox="0 0 24 24" aria-hidden="true">
      <path d="M4 9.5h3.2L12 5.6v12.8L7.2 14.5H4a1 1 0 0 1-1-1v-3a1 1 0 0 1 1-1Z" fill="currentColor" />
      <path
        d="M15.2 9.1a4 4 0 0 1 0 5.8M17.6 6.4a7.6 7.6 0 0 1 0 11.2"
        fill="none"
        stroke="currentColor"
        stroke-width="1.9"
        stroke-linecap="round"
      />
    </svg>
    <!-- #endif -->
    <!-- 小程序：同造型 PNG（WXSS 不支持内联 SVG），按深浅主题切换颜色 -->
    <!-- #ifndef H5 -->
    <image
      class="pronounce-btn__img"
      :src="isDark ? '/static/theme/speaker-light.png' : '/static/theme/speaker-dark.png'"
      mode="aspectFit"
    />
    <!-- #endif -->
  </button>
</template>

<script setup>
import { computed } from 'vue'
import { useTheme } from '../utils/theme.js'
import { speakWord } from '../utils/speech.js'

const props = defineProps({
  word: {
    type: String,
    default: ''
  },
  small: {
    type: Boolean,
    default: false
  }
})

const { isDark } = useTheme()
const label = computed(() => (props.word ? `播放 ${props.word} 发音` : '播放发音'))

function onTap() {
  if (!props.word) return
  speakWord(props.word)
}
</script>

<style>
.pronounce-btn {
  flex: none;
  width: 44px;
  height: 44px;
  min-width: 44px;
  padding: 0;
  margin: 0;
  border: none;
  border-radius: 50%;
  background: transparent;
  color: var(--accent-deep);
  display: flex;
  align-items: center;
  justify-content: center;
  line-height: 1;
  transition: opacity var(--motion-fast) ease, transform var(--motion-fast) ease;
}

.pronounce-btn::after {
  border: none;
}

.pronounce-btn__svg {
  width: 22px;
  height: 22px;
  display: block;
}

.pronounce-btn__img {
  width: 22px;
  height: 22px;
  display: block;
}

.pronounce-btn--sm {
  width: 40px;
  height: 40px;
  min-width: 40px;
}

.pronounce-btn--sm .pronounce-btn__svg,
.pronounce-btn--sm .pronounce-btn__img {
  width: 20px;
  height: 20px;
}

.pronounce-btn--dark {
  color: #DCEBFA;
}

.pronounce-btn--hover {
  opacity: 0.72;
  transform: scale(0.94);
}
</style>
