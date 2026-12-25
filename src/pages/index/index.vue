<template>
  <view class="page index-page" :class="themeClass">
    <!-- 全屏固定场景底图：由参考原图提取的真实冰山/水波/星光，无方框、无模糊补丁 -->
    <view class="scene" :style="sceneStyle" aria-hidden="true">
      <!-- 小程序 WXSS 不支持本地 background-image，使用全屏固定 <image> 铺底 -->
      <!-- #ifndef H5 -->
      <image class="scene__img" :src="bgImage" mode="aspectFill" />
      <!-- #endif -->
    </view>

    <!-- 太阳/月亮主题切换：H5 右上角；小程序左上角，避开右上角系统胶囊 -->
    <view class="top-bar" :style="topBarStyle">
      <theme-toggle />
    </view>

    <view class="content">
      <!-- 顶部居中：图1 圆形冰山封面 + 干净品牌层级 -->
      <view class="hero anim-float-up">
        <view class="hero__cover">
          <image
            v-if="coverImage"
            class="hero__cover-image"
            :src="coverImage"
            mode="aspectFill"
          />
          <view v-else class="hero__water">
            <view class="hero__ripple hero__ripple--outer"></view>
            <view class="hero__ripple hero__ripple--mid"></view>
            <view class="hero__ripple hero__ripple--inner"></view>
          </view>
        </view>
        <text class="hero__brand">词落屿</text>
        <text class="hero__en">Words on the Isle</text>
        <text class="hero__title">Words beneath the surface.</text>
        <text class="hero__motto-cn">每一个单词，都藏着一座冰山</text>
      </view>

      <!-- 中间宽幅 DOM 玻璃单词卡：浅色左文右环 / 深色居中文字 + 右侧发光进度 -->
      <view class="stage anim-float-up">
        <view class="preview-card card-shadow">
          <view class="preview-card__body">
            <view class="preview-card__head">
              <text class="preview-card__word">{{ previewWord.word }}</text>
              <pronounce-button class="preview-card__speak" :word="previewWord.word" small />
              <text class="preview-card__phonetic" v-if="previewWord.phonetic">{{ previewWord.phonetic }}</text>
            </view>
            <text class="preview-card__meaning">{{ previewWord.meaning }}</text>
            <text class="preview-card__example" v-if="previewWord.example">{{ previewWord.example }}</text>
            <text class="preview-card__example-zh" v-if="previewWord.exampleZh">{{ previewWord.exampleZh }}</text>
          </view>
          <view class="preview-card__ring" :style="{ backgroundImage: ringGradient }"></view>
          <view class="preview-card__bar">
            <view class="preview-card__bar-glow" :style="{ height: barHeight }"></view>
          </view>
        </view>
      </view>

      <!-- 底部：宽胶囊开始学习按钮 + 极淡一行今日记录入口 -->
      <view class="index-page__footer anim-float-up">
        <button
          class="btn-primary"
          :class="{ 'btn-primary--disabled': !hasPlan }"
          :disabled="!hasPlan"
          hover-class="btn-primary--active"
          @click="startStudy"
        >{{ hasPlan ? '开始学习' : '今日已完成' }}</button>

        <view class="today-entry" hover-class="today-entry--active" @click="openRecords">
          <text class="today-entry__text">今日学习记录 · 去记录页</text>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { computed, ref } from 'vue'
import { onHide, onShow, onUnload } from '@dcloudio/uni-app'
import ThemeToggle from '../../components/ThemeToggle.vue'
import PronounceButton from '../../components/PronounceButton.vue'
import vocab from '../../data/index.js'
import { isDue, localToday } from '../../engine/srs.js'
import { planSession } from '../../engine/session.js'
import * as repository from '../../storage/repository.js'
import { localNowIso } from '../../utils/format.js'
import { setPendingSession } from '../../utils/sessionBus.js'
import { useTheme } from '../../utils/theme.js'
import { destroySpeak, stopSpeak } from '../../utils/speech.js'
import bgLight from '../../static/bg-light.jpg'
import bgDark from '../../static/bg-dark.jpg'

const { themeClass, isDark } = useTheme()

// 底图与圆形封面均为参考原图提取的分层素材（src/static/）
// H5 通过 Vite 资源引用生成相对路径，保证根路径/子路径/本地预览均可加载
const sceneStyle = computed(() => ({
  backgroundImage: `url(${isDark.value ? bgDark : bgLight})`
}))
// H5 使用 Vite 打包后的资源引用；小程序 <image> 统一使用以 / 开头的根目录路径，
// 避免被解析成 pages/index/static/... 的页面相对路径导致裂图
// #ifdef H5
const bgImage = computed(() => isDark.value ? bgDark : bgLight)
const coverImage = '/static/isle-icon.jpg'
// #endif
// #ifndef H5
const bgImage = computed(() => isDark.value ? '/static/bg-dark.jpg' : '/static/bg-light.jpg')
const coverImage = '/static/isle-icon.jpg'
// #endif

// 小程序：主题按钮放左上角，纵向与右上角系统胶囊对齐（通过胶囊位置动态计算，失败时回退 CSS 顶部）
const topBarStyle = ref({})
function syncTopBar() {
  // #ifdef MP-WEIXIN
  try {
    const rect = uni.getMenuButtonBoundingClientRect()
    if (rect && rect.top > 0 && rect.height > 0) {
      const btnSize = 44
      const top = Math.max(rect.top, rect.top + (rect.height - btnSize) / 2)
      topBarStyle.value = { left: '16px', right: 'auto', top: `${Math.round(top)}px` }
    }
  } catch (e) {}
  // #endif
}

const progressMap = ref({})
const records = ref([])
const today = localToday()
const vocabTotal = vocab.length

const currentPlan = computed(() => planSession({
  vocab,
  progressMap: progressMap.value,
  today
}))

const hasPlan = computed(() => currentPlan.value.newWords.length + currentPlan.value.reviewWords.length > 0)
const dueCount = computed(() => Object.values(progressMap.value).filter((p) => isDue(p, today)).length)
const masteredCount = computed(() => Object.values(progressMap.value).filter((p) => p && p.stage >= 5).length)
const islePercent = computed(() => vocabTotal ? Math.min(100, Math.round((masteredCount.value / vocabTotal) * 100)) : 0)

// 浅色环形进度：柔和雾蓝轨道（0% 时对齐参考图），有进度时弧线加深
const ringGradient = computed(() => {
  const deg = Math.round((islePercent.value / 100) * 360)
  return `conic-gradient(from -90deg, var(--accent-deep) 0deg, var(--accent) ${deg}deg, var(--ring-track) ${deg}deg, var(--ring-track) 360deg)`
})

// 深色竖向发光进度：保底 24% 中央柔光段对齐参考图，真实进度更高时随之增长
const barHeight = computed(() => `${Math.max(24, islePercent.value)}%`)

// 首页示例词固定为 balance（优先取词库真实数据，严格对齐参考图文案与音标）
const previewWord = computed(() => {
  const entry = vocab.find((w) => w.word === 'balance')
  return {
    word: entry?.word || 'balance',
    phonetic: entry?.phonetic || '/ˈbæləns/',
    meaning: 'n. 平衡；余额',
    example: 'You must keep a balance.',
    exampleZh: '你必须保持平衡。'
  }
})

function refresh() {
  syncTopBar()
  progressMap.value = repository.getAllProgress() || {}
  records.value = repository.getAllRecords() || []
}

onShow(refresh)
onHide(stopSpeak)
onUnload(destroySpeak)

function openRecords() {
  uni.switchTab({ url: '/pages/records/records' })
}

function startStudy() {
  const planned = planSession({ vocab, progressMap: progressMap.value, today })
  if (!planned.newWords.length && !planned.reviewWords.length) return
  setPendingSession({
    planned,
    startedAt: localNowIso(),
    progressMap: progressMap.value
  })
  uni.navigateTo({ url: '/pages/study/study' })
}
</script>

<style>
/* ============================================================
 * 首页视觉：全屏固定底图（cover/center）+ 真实 DOM 玻璃交互组件
 * 移动端单列居中，桌面端最大宽度 500px 居中，背景始终铺满全屏
 * ============================================================ */
.page.index-page {
  position: relative;
  isolation: isolate;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  width: 100%;
  max-width: none;
  min-height: 100vh;
  min-height: 100dvh;
  margin: 0;
  padding: 0;
  background: transparent;
  color: var(--text-primary);
}

.index-page::after {
  display: none;
}

/* 全屏固定背景层：无裁剪容器、无滤镜、无外框阴影 */
.scene {
  position: fixed;
  inset: 0;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  height: 100dvh;
  z-index: -1;
  background-size: cover;
  background-position: center;
  background-repeat: no-repeat;
  pointer-events: none;
}

.scene__img {
  width: 100%;
  height: 100%;
  display: block;
}

.top-bar {
  position: fixed;
  top: calc(var(--status-bar-height, 0px) + 14px);
  right: 16px;
  z-index: 3;
  display: flex;
  justify-content: flex-end;
}

/* #ifdef MP-WEIXIN */
/* 小程序右上角是系统胶囊（··· / ◎），主题按钮改停左上角安全区 */
.top-bar {
  left: 16px;
  right: auto;
  justify-content: flex-start;
}
/* #endif */

.content {
  position: relative;
  z-index: 1;
  width: calc(100vw - 40px);
  max-width: 540px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 22px;
}

/* ---------- 顶部 hero ---------- */
.hero {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
}

.hero__cover {
  width: 84px;
  height: 84px;
  border-radius: 50%;
  overflow: hidden;
  box-shadow: var(--shadow-card);
  border: 1px solid var(--cover-ring);
}

.hero__cover-image {
  width: 100%;
  height: 100%;
  display: block;
}

.hero__water {
  position: relative;
  width: 100%;
  height: 100%;
  border-radius: 50%;
  background: radial-gradient(circle at 50% 38%, var(--bg-card-strong) 0%, var(--bg-tint) 52%, var(--accent-soft) 100%);
}

.hero__ripple {
  position: absolute;
  left: 50%;
  top: 50%;
  border-radius: 50%;
  border: 1px solid var(--water-line);
  transform: translate(-50%, -50%);
}

.hero__ripple--outer { width: 76px; height: 76px; opacity: 0.55; }
.hero__ripple--mid { width: 52px; height: 52px; opacity: 0.7; }
.hero__ripple--inner { width: 28px; height: 28px; opacity: 0.9; }

.hero__brand {
  margin-top: 10px;
  font-size: 21px;
  font-weight: 600;
  color: var(--text-primary);
  letter-spacing: 4px;
  line-height: 1.25;
}

.hero__en {
  margin-top: 2px;
  font-size: 10px;
  font-weight: 400;
  color: var(--accent-deep);
  letter-spacing: 2px;
  line-height: 1.3;
}

.hero__title {
  margin-top: 6px;
  font-size: 20px;
  font-weight: 500;
  color: var(--text-primary);
  letter-spacing: 0.2px;
  line-height: 1.3;
}

.hero__motto-cn {
  margin-top: 3px;
  font-size: 12px;
  font-weight: 400;
  color: var(--text-secondary);
  letter-spacing: 0.6px;
  line-height: 1.4;
}

/* ---------- 中间 DOM 玻璃单词卡 ---------- */
.stage {
  width: 100%;
  display: flex;
  justify-content: center;
}

.preview-card {
  width: 100%;
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.72) 0%, rgba(238, 247, 255, 0.46) 100%);
  border-radius: 26px;
  border: 1px solid rgba(255, 255, 255, 0.96);
  backdrop-filter: blur(18px) saturate(140%);
  -webkit-backdrop-filter: blur(18px) saturate(140%);
  padding: 24px 22px;
  display: flex;
  align-items: center;
  gap: 14px;
  min-height: 158px;
  box-shadow:
    0 16px 38px rgba(127, 179, 232, 0.20),
    0 4px 12px rgba(127, 179, 232, 0.10),
    inset 0 1px 0 rgba(255, 255, 255, 0.98),
    inset 0 0 30px rgba(255, 255, 255, 0.52);
}

/* 发音按钮：44px 热区，用负外边距收紧视觉占位，不挤动原卡片排版 */
.preview-card__speak {
  align-self: center;
  margin-left: -12px;
  margin-right: -14px;
}

.preview-card__body {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 7px;
}

.preview-card__head {
  display: flex;
  align-items: baseline;
  flex-wrap: wrap;
  gap: 8px;
}

.preview-card__word {
  font-size: 38px;
  font-weight: 700;
  color: #14243B;
  line-height: 1.2;
  word-break: break-word;
}

.preview-card__phonetic {
  font-size: 13px;
  font-weight: 400;
  color: #6C8299;
  line-height: 1.4;
}

.preview-card__meaning {
  font-size: 15px;
  font-weight: 600;
  color: #243A52;
  line-height: 1.5;
}

.preview-card__example {
  font-size: 13px;
  font-weight: 400;
  color: #4A6178;
  line-height: 1.5;
}

.preview-card__example-zh {
  font-size: 11px;
  font-weight: 400;
  color: #7C91A6;
  line-height: 1.4;
}

/* 浅色：右侧细柔浅蓝环形进度（透明内孔，细而不笨重） */
.preview-card__ring {
  flex: none;
  width: 90px;
  height: 90px;
  border-radius: 50%;
  filter: drop-shadow(0 2px 6px rgba(127, 179, 232, 0.22));
  -webkit-mask: radial-gradient(farthest-side, transparent calc(100% - 7px), #000 calc(100% - 6px));
  mask: radial-gradient(farthest-side, transparent calc(100% - 7px), #000 calc(100% - 6px));
}

/* 深色：右侧竖向发光进度（浅色隐藏） */
.preview-card__bar {
  display: none;
}

/* ---------- 底部按钮与极淡记录入口 ---------- */
.index-page__footer {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}

.btn-primary {
  width: 240px;
  height: 50px;
  line-height: 50px;
  padding: 0 28px;
  background: var(--btn-bg);
  color: var(--text-on-accent);
  border: 1px solid rgba(255, 255, 255, 0.72);
  border-radius: var(--radius-btn);
  font-size: 16px;
  font-weight: 500;
  letter-spacing: 1px;
  box-shadow: var(--shadow-btn);
  transition: background var(--motion-fast) ease, box-shadow var(--motion-fast) ease;
}

.btn-primary::after {
  border: none;
}

.btn-primary--active {
  background: var(--accent-deep);
}

.btn-primary--disabled {
  background: var(--bg-tint);
  color: var(--text-hint);
  box-shadow: none;
}

.today-entry {
  padding: 2px 12px;
}

.today-entry__text {
  font-size: 11px;
  font-weight: 400;
  color: var(--text-hint);
  opacity: 0.8;
  letter-spacing: 0.4px;
}

.today-entry--active .today-entry__text {
  opacity: 1;
}

/* ============================================================
 * 深色首页：全屏夜湖底图 + 冰蓝发光玻璃卡 + 竖向发光进度
 * ============================================================ */
/* 深色下隐藏圆形封面，由底图真实冰山承接图3顶部视觉 */
.theme-dark .hero__cover {
  display: none;
}

.theme-dark .hero__brand {
  margin-top: 0;
  color: #F2F8FF;
  text-shadow: 0 2px 12px rgba(10, 20, 34, 0.7);
}

.theme-dark .hero__en {
  color: #A6CDF2;
  text-shadow: 0 1px 10px rgba(10, 20, 34, 0.7);
}

.theme-dark .hero__title {
  color: #F4F9FF;
  text-shadow: 0 2px 14px rgba(10, 20, 34, 0.7);
}

.theme-dark .hero__motto-cn {
  color: rgba(205, 226, 246, 0.8);
  text-shadow: 0 1px 10px rgba(10, 20, 34, 0.72);
}

.theme-dark .preview-card {
  background: linear-gradient(135deg, rgba(42, 68, 98, 0.62) 0%, rgba(18, 36, 58, 0.72) 100%);
  border: 1px solid rgba(178, 216, 248, 0.52);
  box-shadow:
    0 14px 38px rgba(6, 16, 30, 0.36),
    0 0 24px rgba(166, 205, 242, 0.18),
    inset 0 1px 0 rgba(230, 244, 255, 0.36),
    inset 0 0 26px rgba(166, 205, 242, 0.12);
  padding: 24px 24px;
  min-height: 164px;
  text-align: center;
}

.theme-dark /* 发音按钮：44px 热区，用负外边距收紧视觉占位，不挤动原卡片排版 */
.preview-card__speak {
  align-self: center;
  margin-left: -12px;
  margin-right: -14px;
}

.preview-card__body {
  align-items: center;
  gap: 6px;
}

.theme-dark .preview-card__head {
  width: 100%;
  justify-content: center;
  flex-wrap: nowrap;
}

.theme-dark .preview-card__word {
  font-size: 38px;
  font-weight: 700;
  color: #F4F9FF;
  white-space: nowrap;
}

.theme-dark .preview-card__phonetic {
  color: rgba(196, 220, 242, 0.76);
}

.theme-dark .preview-card__meaning {
  font-size: 15px;
  color: #E6F2FD;
}

.theme-dark .preview-card__example {
  font-size: 13px;
  color: rgba(205, 225, 244, 0.86);
}

.theme-dark .preview-card__example-zh {
  font-size: 11px;
  color: rgba(196, 220, 242, 0.62);
}

.theme-dark .preview-card__ring {
  display: none;
}

.theme-dark .preview-card__bar {
  display: flex;
  flex: none;
  align-items: center;
  justify-content: center;
  width: 9px;
  height: 150px;
  border-radius: 999px;
  background: rgba(166, 205, 242, 0.26);
  box-shadow: 0 0 12px rgba(166, 205, 242, 0.24), inset 0 0 4px rgba(230, 244, 255, 0.22);
}

.theme-dark .preview-card__bar-glow {
  width: 9px;
  border-radius: 999px;
  background: linear-gradient(180deg, rgba(166, 205, 242, 0.1) 0%, #CBE7FF 50%, rgba(166, 205, 242, 0.1) 100%);
  box-shadow: 0 0 14px rgba(166, 205, 242, 0.8), 0 0 26px rgba(166, 205, 242, 0.42);
}

.theme-dark .btn-primary {
  background: linear-gradient(180deg, #DDEEFF 0%, #A9D0F3 100%);
  color: #16283B;
  box-shadow: 0 0 18px rgba(166, 205, 242, 0.45), 0 8px 24px rgba(8, 20, 36, 0.24);
}

.theme-dark .today-entry__text {
  color: rgba(196, 220, 242, 0.62);
}

/* ============================================================
 * 桌面端：背景全幅铺满，内容最大宽度 500px 居中，四周大量留白
 * ============================================================ */
@media (min-width: 520px) {
  /* #ifdef H5 */
  .top-bar {
    right: max(16px, calc((100vw - 540px) / 2 + 4px));
  }
  /* #endif */

  .content {
    width: 100%;
    max-width: 540px;
    gap: 26px;
  }

  .hero__cover {
    width: 102px;
    height: 102px;
  }

  .hero__brand {
    margin-top: 12px;
    font-size: 25px;
  }

  .hero__en {
    font-size: 11px;
  }

  .hero__title {
    margin-top: 6px;
    font-size: 24px;
  }

  .hero__motto-cn {
    font-size: 14px;
  }

  .preview-card {
    min-height: 184px;
    padding: 30px 34px;
    gap: 24px;
  }

  .preview-card__word {
    font-size: 48px;
  }

  .preview-card__phonetic {
    font-size: 15px;
  }

  .preview-card__meaning {
    font-size: 18px;
  }

  .preview-card__example {
    font-size: 15px;
  }

  .preview-card__example-zh {
    font-size: 12px;
  }

  .preview-card__ring {
    width: 110px;
    height: 110px;
    -webkit-mask: radial-gradient(farthest-side, transparent calc(100% - 8px), #000 calc(100% - 7px));
    mask: radial-gradient(farthest-side, transparent calc(100% - 8px), #000 calc(100% - 7px));
  }

  .btn-primary {
    width: 260px;
    height: 52px;
    line-height: 52px;
    font-size: 18px;
  }

  .page.index-page.theme-dark .content {
    gap: 14px;
    transform: translateY(12px);
  }

  .theme-dark .hero {
    margin-top: 20px;
  }

  .theme-dark .preview-card {
    max-width: 380px;
    min-height: 184px;
    padding: 28px 28px;
    gap: 18px;
  }

  .theme-dark .preview-card__word {
    font-size: 44px;
  }

  .theme-dark .preview-card__phonetic {
    font-size: 14px;
  }

  .theme-dark .preview-card__bar {
    height: 180px;
    width: 10px;
  }

  .theme-dark .preview-card__bar-glow {
    width: 10px;
  }
}
</style>
