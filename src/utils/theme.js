import { computed, ref } from 'vue'

const STORAGE_KEY = 'ciluoyu_theme'
const theme = ref('light')

function readStoredTheme() {
  try {
    const value = uni.getStorageSync(STORAGE_KEY)
    return value === 'dark' ? 'dark' : 'light'
  } catch (e) {
    return 'light'
  }
}

function applyChrome(value) {
  const isDark = value === 'dark'
  // #ifdef H5
  if (typeof document !== 'undefined' && document.documentElement) {
    document.documentElement.setAttribute('data-theme', value)
    try {
      localStorage.setItem(STORAGE_KEY, value)
    } catch (e) {}
  }
  // #endif

  // 原生页面背景色（小程序）：跟随主题，避免浅色模式出现深色底、深色模式透出浅底
  try {
    uni.setBackgroundColor({
      backgroundColor: isDark ? '#142131' : '#EEF5FC',
      backgroundColorTop: isDark ? '#1B2C42' : '#F7FBFF',
      backgroundColorBottom: isDark ? '#101C2B' : '#DCEBFA'
    })
  } catch (e) {}

  try {
    uni.setNavigationBarColor({
      frontColor: isDark ? '#ffffff' : '#000000',
      backgroundColor: isDark ? '#142131' : '#EEF5FC'
    })
  } catch (e) {}

  try {
    uni.setTabBarStyle({
      backgroundColor: isDark ? '#1B2C40' : '#FFFFFF',
      borderStyle: isDark ? 'black' : 'white',
      color: isDark ? '#7C94AC' : '#93A3B8',
      selectedColor: isDark ? '#A6CDF2' : '#7FB3E8'
    })
  } catch (e) {}

  // H5 编译后 tabBar 图标路径带前导斜杠（/static/tabbar/...），小程序为相对路径
  // 条件编译确保双端都不出现 404 裂图
  const suffix = isDark ? '-dark' : ''
  // #ifdef H5
  const prefix = '/static/tabbar/'
  // #endif
  // #ifndef H5
  const prefix = 'static/tabbar/'
  // #endif
  const items = [
    { index: 0, name: 'home', text: '今日学习' },
    { index: 1, name: 'records', text: '记录' },
    { index: 2, name: 'stats', text: '统计' },
    { index: 3, name: 'profile', text: '我的' }
  ]
  for (const item of items) {
    try {
      uni.setTabBarItem({
        index: item.index,
        text: item.text,
        iconPath: `${prefix}${item.name}${suffix}.png`,
        selectedIconPath: `${prefix}${item.name}${suffix}-active.png`
      })
    } catch (e) {}
  }
}

export function initTheme() {
  theme.value = readStoredTheme()
  applyChrome(theme.value)
  return theme.value
}

export function setTheme(value) {
  const next = value === 'dark' ? 'dark' : 'light'
  theme.value = next
  try {
    uni.setStorageSync(STORAGE_KEY, next)
  } catch (e) {}
  applyChrome(next)
  return next
}

export function toggleTheme() {
  return setTheme(theme.value === 'dark' ? 'light' : 'dark')
}

export function useTheme() {
  return {
    theme,
    isDark: computed(() => theme.value === 'dark'),
    themeClass: computed(() => (theme.value === 'dark' ? 'theme-dark' : 'theme-light')),
    toggleTheme,
    setTheme
  }
}
