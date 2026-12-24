<template>
  <view class="word-card">
    <view class="word-card__mode" v-if="mode">
      <text class="word-card__mode-text">{{ mode === 'new' ? '新词' : '复习' }}</text>
    </view>

    <view class="word-card__body">
      <text class="word-card__word">{{ word.word }}</text>
      <text class="word-card__phonetic" v-if="word.phonetic">{{ word.phonetic }}</text>

      <view class="word-card__reveal" v-if="showMeaning">
        <view class="word-card__meaning">
          <text class="word-card__meaning-text">{{ word.meaning }}</text>
        </view>
        <view class="word-card__example" v-if="word.example">
          <text class="word-card__example-text">{{ word.example }}</text>
        </view>
      </view>
      <view class="word-card__hint" v-else>
        <text class="word-card__hint-text">想一想，再点击下方「显示释义」</text>
      </view>
    </view>
  </view>
</template>

<script setup>
defineProps({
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
</script>

<style>
.word-card {
  background: var(--bg-card);
  border-radius: var(--radius-card);
  border: 0.5px solid var(--border);
  box-shadow: var(--shadow-card);
  padding: 24px var(--space-card) 36px;
  min-height: 320px;
  display: flex;
  flex-direction: column;
  align-items: center;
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

@keyframes word-flip {
  from {
    opacity: 0;
    transform: rotateX(35deg) translateY(6px);
  }
  to {
    opacity: 1;
    transform: rotateX(0deg) translateY(0);
  }
}

.word-card__word {
  font-size: 28px;
  font-weight: 500;
  color: var(--text-primary);
  line-height: 1.4;
  text-align: center;
  word-break: break-word;
  animation: word-flip var(--motion-normal) ease-out both;
}

.word-card__phonetic {
  margin-top: 10px;
  font-size: 12px;
  font-weight: 400;
  color: var(--text-secondary);
  animation: word-flip var(--motion-normal) ease-out both;
}

.word-card__reveal {
  width: 100%;
  margin-top: 36px;
  display: flex;
  flex-direction: column;
  gap: 12px;
  animation: float-up var(--motion-fast) ease-out both;
}

.word-card__meaning {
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
  background: var(--bg-tint-soft);
  border-radius: var(--radius-btn);
  padding: 14px 16px;
}

.word-card__example-text {
  font-size: 13px;
  font-weight: 400;
  color: var(--text-secondary);
  line-height: 1.6;
}

.word-card__hint {
  margin-top: 48px;
}

.word-card__hint-text {
  font-size: 12px;
  font-weight: 400;
  color: var(--text-hint);
}
</style>
