<script>
import { initTheme } from './utils/theme.js'

export default {
  onLaunch() {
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
</style>
