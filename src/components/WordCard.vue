<template>
  <view
    class="word-card"
    :class="{ 'word-card--flipped': showMeaning }"
    @click="onFlip"
  >
    <view class="word-card__flipper">
      <!-- 正面：单词 + 音标 -->
      <view class="word-card__face word-card__face--front">
        <view class="word-card__mode" v-if="mode">
          <text class="word-card__mode-text">{{ mode === 'new' ? '新词' : '复习' }}</text>
        </view>
        <view class="word-card__body">
          <view class="word-card__word-row">
            <text class="word-card__word">{{ word.word }}</text>
            <pronounce-button :word="word.word" small />
          </view>
          <text class="word-card__phonetic" v-if="word.phonetic">{{ word.phonetic }}</text>
          <text class="word-card__hint-text">轻触卡片，潜入词面之下</text>
        </view>
      </view>

      <!-- 背面：释义 + 例句 + 词根/等级兼容字段 -->
      <view class="word-card__face word-card__face--back">
        <view class="word-card__mode" v-if="mode">
          <text class="word-card__mode-text">{{ mode === 'new' ? '新词' : '复习' }}</text>
        </view>
        <view class="word-card__body word-card__body--back">
          <view class="word-card__back-row">
            <text class="word-card__back-word">{{ word.word }}</text>
            <pronounce-button :word="word.word" small />
          </view>
          <view class="word-card__meaning">
            <text class="word-card__meaning-text">{{ word.meaning }}</text>
          </view>
          <view class="word-card__example" v-if="word.example">
            <text class="word-card__example-text">{{ word.example }}</text>
            <text class="word-card__example-zh" v-if="word.exampleZh">{{ word.exampleZh }}</text>
          </view>
          <view class="word-card__meta" v-if="extraInfo">
            <text class="word-card__meta-text">{{ extraInfo }}</text>
          </view>
          <view class="word-card__level" v-if="levelLabel">
            <text class="word-card__level-text">{{ levelLabel }}</text>
          </view>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { computed } from 'vue'
import PronounceButton from './PronounceButton.vue'

const props = defineProps({
  word: {
    type: Object,
    required: true
  },
  showMeaning: {
    type: Boolean,
    default: false
  },
  mode: {
    type: String,
    default: ''
  }
})

const emit = defineEmits(['flip'])

function onFlip() {
  emit('flip')
}

// 兼容字段：词库暂无词根时不破坏数据结构，回退到助记 / 词源 / 等级
const extraInfo = computed(() => {
  const w = props.word || {}
  return w.root || mnemonicOrEtymology(w) || ''
})

function mnemonicOrEtymology(w) {
  return w.mnemonic || w.etymology || ''
}

const levelLabel = computed(() => {
  const level = props.word?.level
  return level === 'cet4' ? 'CET-4 四级' : (level ? String(level) : 'CET-4 四级')
})
</script>

<style>
.word-card {
  flex: 1;
  min-height: 340px;
  perspective: 1200px;
}

.word-card__flipper {
  position: relative;
  width: 100%;
  min-height: 340px;
  transition: transform var(--motion-normal) cubic-bezier(0.4, 0.2, 0.2, 1);
  transform-style: preserve-3d;
}

.word-card--flipped .word-card__flipper {
  transform: rotateY(180deg);
}

.word-card__face {
  position: absolute;
  left: 0;
  top: 0;
  right: 0;
  bottom: 0;
  background: var(--bg-card);
  border-radius: var(--radius-card);
  border: 0.5px solid var(--glass-border);
  box-shadow: var(--shadow-card);
  backdrop-filter: var(--glass-blur);
  -webkit-backdrop-filter: var(--glass-blur);
  padding: 24px var(--space-card) 32px;
  display: flex;
  flex-direction: column;
  align-items: center;
  backface-visibility: hidden;
  -webkit-backface-visibility: hidden;
}

.word-card__face--back {
  transform: rotateY(180deg);
}

.word-card__mode {
  align-self: flex-start;
  background: var(--bg-tint);
  border-radius: var(--radius-pill);
  padding: 4px 14px;
}

.word-card__mode-text {
  font-size: 12px;
  font-weight: 400;
  color: var(--accent-deep);
}

.word-card__body {
  width: 100%;
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

.word-card__body--back {
  justify-content: flex-start;
  padding-top: 18px;
  gap: 11px;
}

.word-card__word-row,
.word-card__back-row {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 2px;
}

.word-card__word {
  font-size: 30px;
  font-weight: 500;
  color: var(--text-primary);
  line-height: 1.4;
  text-align: center;
  word-break: break-word;
  box-shadow: var(--glow);
}

.word-card__phonetic {
  margin-top: 10px;
  font-size: 13px;
  font-weight: 400;
  color: var(--text-secondary);
}

.word-card__hint-text {
  margin-top: 56px;
  font-size: 12px;
  font-weight: 400;
  color: var(--text-hint);
  letter-spacing: 0.4px;
}

.word-card__back-word {
  font-size: 20px;
  font-weight: 500;
  color: var(--text-primary);
  line-height: 1.3;
}

.word-card__meaning {
  width: 100%;
  background: var(--bg-tint);
  border-radius: var(--radius-btn);
  padding: 14px 16px;
}

.word-card__meaning-text {
  font-size: 15px;
  font-weight: 400;
  color: var(--text-primary);
  line-height: 1.6;
}

.word-card__example {
  width: 100%;
  background: var(--bg-tint-soft);
  border-radius: var(--radius-btn);
  padding: 11px 14px;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.word-card__example-text {
  font-size: 13px;
  font-weight: 400;
  color: var(--text-secondary);
  line-height: 1.6;
}

.word-card__example-zh {
  font-size: 11px;
  font-weight: 400;
  color: var(--text-hint);
  line-height: 1.5;
}

.word-card__meta {
  width: 100%;
  padding: 2px 4px;
}

.word-card__meta-text {
  font-size: 12px;
  font-weight: 400;
  color: var(--text-secondary);
  line-height: 1.6;
}

.word-card__level {
  align-self: flex-start;
  background: var(--bg-tint-soft);
  border-radius: var(--radius-pill);
  padding: 4px 12px;
}

.word-card__level-text {
  font-size: 11px;
  font-weight: 400;
  color: var(--accent-deep);
}
</style>
