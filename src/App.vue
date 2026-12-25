<script>
import { initTheme } from './utils/theme.js'

export default {
  onLaunch() {
    initTheme()
  },
  onShow() {
    // H5 页面挂载后再次同步导航栏与 tabBar 主题，避免深色模式底栏透白
    initTheme()
  }
}
</script>

<style>
@import './styles/tokens.css';
@import './styles/base.css';

/* 响应式容器：H5 宽屏时内容居中，最大宽度 480px（ui-spec §6） */
.page {
  min-height: 100vh;
  box-sizing: border-box;
  padding: var(--space-page);
  background: var(--bg-page);
  color: var(--text-primary);
}

@media (min-width: 520px) {
  .page {
    max-width: 480px;
    margin: 0 auto;
  }
}

/* #ifdef H5 */
/* H5 原生 tabBar 在深色模式下由 uni-app 内置渲染，直接同步主题色避免底栏透白 */
html[data-theme="dark"] .uni-tabbar {
  background: #1B2C40 !important;
  border-top-color: rgba(166, 205, 242, 0.18) !important;
}
html[data-theme="dark"] .uni-tabbar__bd .uni-tabbar__label {
  color: #7C94AC !important;
}
html[data-theme="dark"] .uni-tabbar__bd.uni-tabbar__item_on .uni-tabbar__label {
  color: #A6CDF2 !important;
}
/* #endif */
</style>
