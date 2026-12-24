<template>
  <view class="page page-placeholder">
    <text class="page-placeholder__title">今日学习</text>
  </view>
</template>

<style>
@import '../../styles/tokens.css';

.page-placeholder {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 60vh;
  background: var(--bg-page);
  color: var(--text-primary);
  font-family: var(--font-system);
}

.page-placeholder__title {
  font-size: 22px;
  font-weight: 500;
}
</style>
