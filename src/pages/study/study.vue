<template>
  <view class="page study-page" :class="themeClass">
    <empty-state
      v-if="!ready"
      title="会话已失效"
      desc="没有找到待学习的内容，请返回首页重新开始"
      action-text="返回首页"
      @action="goHome"
    />

    <template v-else>
      <view class="study-page__top">
        <view class="study-page__meta">
          <text class="study-page__progress-text">{{ currentIndex + 1 }} / {{ queue.length }} · 用时 {{ formatDurationSeconds(elapsedMs) }}</text>
          <theme-toggle />
        </view>
        <view class="progress-track">
          <view class="progress-fill" :style="{ width: progressPercent + '%' }"></view>
        </view>
      </view>

      <word-card
        :key="currentItem.word.id"
        class="study-page__card anim-float-up"
        :word="currentItem.word"
        :mode="currentItem.mode"
        :show-meaning="showMeaning"
        @flip="showMeaning = !showMeaning"
      />

      <view class="study-page__actions">
        <button
          class="btn-reveal"
          hover-class="btn-reveal--active"
          @click="showMeaning = !showMeaning"
        >{{ showMeaning ? '收起释义' : '显示释义' }}</button>

        <view class="study-page__choices">
          <button
            class="btn-wrong"
            hover-class="btn-wrong--active"
            :disabled="settling"
            @click="answer('wrong')"
          >不认识</button>
          <button
            class="btn-correct"
            hover-class="btn-correct--active"
            :disabled="settling"
            @click="answer('correct')"
          >认识</button>
        </view>
      </view>
    </template>
  </view>
</template>

<script setup>
import { computed, ref } from 'vue'
import { onHide, onLoad, onShow, onUnload } from '@dcloudio/uni-app'
import WordCard from '../../components/WordCard.vue'
import EmptyState from '../../components/EmptyState.vue'
import ThemeToggle from '../../components/ThemeToggle.vue'
import { settleSession } from '../../engine/session.js'
import * as repository from '../../storage/repository.js'
import { formatDurationSeconds, localNowIso } from '../../utils/format.js'
import { clearPendingSession, getPendingSession, setResultSummary } from '../../utils/sessionBus.js'
import { useTheme } from '../../utils/theme.js'
import { destroySpeak, stopSpeak } from '../../utils/speech.js'

const { themeClass } = useTheme()

const ready = ref(false)
const queue = ref([])
const currentIndex = ref(0)
const showMeaning = ref(false)
const elapsedMs = ref(0)
const settling = ref(false)

let planned = null
let startedAt = ''
let progressMap = {}
let answers = {}
let itemStart = 0
let timer = null

const currentItem = computed(() => queue.value[currentIndex.value] || { word: {}, mode: '' })
const progressPercent = computed(() => {
  const total = queue.value.length
  return total ? Math.round(((currentIndex.value + 1) / total) * 100) : 0
})

function stopTimer() {
  if (timer) {
    clearInterval(timer)
    timer = null
  }
}

function resumeTimer() {
  stopTimer()
  timer = setInterval(() => {
    elapsedMs.value = Math.max(0, Date.now() - itemStart)
  }, 200)
}

function startTimer() {
  itemStart = Date.now()
  elapsedMs.value = 0
  resumeTimer()
}

onLoad(() => {
  const pending = getPendingSession()
  if (!pending || !pending.planned) return
  planned = pending.planned
  startedAt = pending.startedAt || localNowIso()
  progressMap = pending.progressMap || {}
  const list = [
    ...(planned.newWords || []).map((word) => ({ word, mode: 'new' })),
    ...(planned.reviewWords || []).map((word) => ({ word, mode: 'review' }))
  ]
  if (!list.length) return
  queue.value = list
  answers = {}
  currentIndex.value = 0
  showMeaning.value = false
  settling.value = false
  ready.value = true
  startTimer()
})

onShow(() => {
  if (ready.value) resumeTimer()
})

onHide(() => {
  stopTimer()
  stopSpeak()
})
onUnload(() => {
  stopTimer()
  destroySpeak()
})

function answer(result) {
  if (settling.value || !ready.value) return
  const item = queue.value[currentIndex.value]
  if (!item) return

  answers[item.word.id] = {
    result,
    durationMs: Math.max(0, Date.now() - itemStart)
  }
  showMeaning.value = false
  stopSpeak()
  currentIndex.value += 1

  if (currentIndex.value >= queue.value.length) {
    settle()
  } else {
    startTimer()
  }
}

function settle() {
  settling.value = true
  stopTimer()
  const finishedAt = localNowIso()
  const settled = settleSession({
    planned,
    answers,
    startedAt,
    finishedAt,
    progressMap
  })

  for (const progress of settled.updatedProgress || []) {
    repository.saveProgress(progress)
  }
  for (const record of settled.records || []) {
    repository.appendRecord(record)
  }
  repository.setMeta({
    lastSessionId: settled.session.id,
    lastStudiedAt: finishedAt,
    lastSession: settled.session
  })

  setResultSummary(settled.session)
  clearPendingSession()
  uni.redirectTo({ url: '/pages/result/result' })
}

function goHome() {
  uni.reLaunch({ url: '/pages/index/index' })
}
</script>

<style>
.study-page {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.study-page__top {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding-top: 4px;
}

.study-page__meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.study-page__progress-text {
  font-size: 12px;
  font-weight: 400;
  color: var(--text-secondary);
}

.study-page__timer {
  font-size: 12px;
  font-weight: 400;
  color: var(--text-hint);
}

.progress-track {
  width: 100%;
  height: 6px;
  border-radius: var(--radius-pill);
  background: var(--bg-tint);
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  border-radius: var(--radius-pill);
  background: var(--accent);
  box-shadow: var(--glow);
  transition: width var(--motion-normal) ease;
}

.study-page__card {
  flex: 1;
}

.study-page__actions {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding-bottom: 24px;
}

.btn-reveal {
  width: 100%;
  height: 44px;
  line-height: 44px;
  padding: 0 20px;
  background: var(--bg-tint);
  color: var(--accent-deep);
  border: none;
  border-radius: var(--radius-btn);
  font-size: 15px;
  font-weight: 500;
  transition: background var(--motion-fast) ease;
}

.btn-reveal::after {
  border: none;
}

.btn-reveal--active {
  background: var(--accent-soft);
}

.study-page__choices {
  display: flex;
  gap: 12px;
}

.btn-correct,
.btn-wrong {
  flex: 1;
  height: 48px;
  line-height: 48px;
  padding: 0 12px;
  border: none;
  border-radius: var(--radius-btn);
  font-size: 15px;
  font-weight: 500;
  transition: background var(--motion-fast) ease;
}

.btn-correct::after,
.btn-wrong::after {
  border: none;
}

.btn-correct {
  background: var(--accent);
  color: var(--text-on-accent);
}

.btn-correct--active {
  background: var(--accent-deep);
}

.btn-wrong {
  background: var(--danger-bg);
  color: var(--danger);
}

.btn-wrong--active {
  background: var(--danger);
  color: var(--text-on-accent);
}
</style>
