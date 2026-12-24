<template>
  <view class="page profile-page" :class="themeClass">
    <view class="profile-page__title">
      <view class="profile-page__heading">
        <text class="page-title">我的</text>
        <text class="page-subtitle">词落屿 · 每一个单词，都藏着一座冰山</text>
      </view>
      <theme-toggle />
    </view>

    <view class="panel">
      <text class="panel__title">词库信息</text>
      <view class="vocab-total">
        <text class="vocab-total__num">{{ vocab.length }}</text>
        <text class="vocab-total__unit">词条</text>
      </view>
      <view class="level-list">
        <view class="level-item" v-for="item in levelStats" :key="item.key">
          <text class="level-item__label">{{ item.label }}</text>
          <text class="level-item__count">{{ item.count }}</text>
        </view>
      </view>
    </view>

    <view class="panel">
      <text class="panel__title">学习说明</text>
      <text class="panel__text">每天先学新词，再复习到期旧词。采用 1 / 2 / 4 / 7 / 15 天间隔重复，答错的词次日重现。学习进度与记录保存在本机，换设备或清空数据后不会自动保留。</text>
    </view>

    <view class="panel">
      <view class="setting-row">
        <view class="setting-row__info">
          <text class="panel__title">云同步</text>
          <text class="setting-row__note">可选，首版仅本地</text>
        </view>
        <switch
          :checked="cloudSyncEnabled"
          :color="accentColor"
          @change="onSyncChange"
        />
      </view>
    </view>

    <view class="panel">
      <text class="panel__title">数据管理</text>
      <text class="panel__text">清空后本机全部进度与学习记录将不可恢复，请谨慎操作。</text>
      <button class="btn-danger" hover-class="btn-danger--active" @click="confirmClear">清空本地数据</button>
    </view>
  </view>
</template>

<script setup>
import { computed, ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import ThemeToggle from '../../components/ThemeToggle.vue'
import vocab, { vocabByLevel } from '../../data/index.js'
import * as repository from '../../storage/repository.js'
import * as cloudSync from '../../storage/cloudSync.js'
import { clearSessionBus } from '../../utils/sessionBus.js'
import { useTheme } from '../../utils/theme.js'

const { themeClass, isDark } = useTheme()
const accentColor = computed(() => (isDark.value ? '#A6CDF2' : '#7FB3E8'))
const dangerColor = computed(() => (isDark.value ? '#E3A39A' : '#C97B70'))

const cloudSyncEnabled = ref(false)

const levelStats = [
  { key: 'cet4', label: 'CET-4' },
  { key: 'gaokao', label: '高考词汇' },
  { key: 'core', label: '核心高频' }
].map((item) => ({
  ...item,
  count: (vocabByLevel && vocabByLevel[item.key] ? vocabByLevel[item.key] : []).length
}))

onShow(() => {
  cloudSyncEnabled.value = cloudSync.isEnabled()
})

function onSyncChange(event) {
  const enabled = Boolean(event?.detail?.value)
  cloudSyncEnabled.value = cloudSync.setEnabled(enabled)
}

function confirmClear() {
  uni.showModal({
    title: '清空本地数据',
    content: '将清除全部学习进度与记录，且无法恢复，确定继续吗？',
    confirmText: '清空',
    confirmColor: dangerColor.value,
    success: (res) => {
      if (!res.confirm) return
      repository.clearAll()
      clearSessionBus()
      cloudSyncEnabled.value = cloudSync.isEnabled()
      uni.showToast({ title: '已清空', icon: 'none' })
    }
  })
}
</script>

<style>
.profile-page {
  display: flex;
  flex-direction: column;
  gap: var(--space-gap);
}

.profile-page__title {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  padding-top: 4px;
  margin-bottom: 6px;
}

.profile-page__heading {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.page-title {
  font-size: 22px;
  font-weight: 500;
  color: var(--text-primary);
}

.page-subtitle {
  font-size: 12px;
  font-weight: 400;
  color: var(--text-secondary);
}

.panel {
  background: var(--bg-card);
  border-radius: var(--radius-card);
  border: 0.5px solid var(--glass-border);
  box-shadow: var(--shadow-card);
  padding: var(--space-card);
  display: flex;
  flex-direction: column;
  gap: 12px;
  animation: float-up var(--motion-normal) ease-out both;
}

.panel__title {
  font-size: 16px;
  font-weight: 500;
  color: var(--text-primary);
}

.panel__text {
  font-size: 13px;
  font-weight: 400;
  color: var(--text-secondary);
  line-height: 1.7;
}

.vocab-total {
  display: flex;
  align-items: baseline;
  gap: 6px;
}

.vocab-total__num {
  font-size: 32px;
  font-weight: 500;
  color: var(--accent-deep);
  line-height: 1.2;
}

.vocab-total__unit {
  font-size: 13px;
  font-weight: 400;
  color: var(--text-secondary);
}

.level-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.level-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-top: 8px;
  border-top: 0.5px solid var(--border);
}

.level-item__label {
  font-size: 14px;
  font-weight: 400;
  color: var(--text-primary);
}

.level-item__count {
  font-size: 14px;
  font-weight: 500;
  color: var(--text-secondary);
}

.setting-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.setting-row__info {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.setting-row__note {
  font-size: 12px;
  font-weight: 400;
  color: var(--text-hint);
}

.btn-danger {
  margin-top: 4px;
  width: 100%;
  height: 44px;
  line-height: 44px;
  padding: 0 20px;
  background: var(--danger-bg);
  color: var(--danger);
  border: none;
  border-radius: var(--radius-btn);
  font-size: 15px;
  font-weight: 500;
  transition: background var(--motion-fast) ease;
}

.btn-danger::after {
  border: none;
}

.btn-danger--active {
  background: var(--danger);
  color: var(--text-on-accent);
}
</style>
