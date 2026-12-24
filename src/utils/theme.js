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

  const suffix = isDark ? '-dark' : ''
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
        iconPath: `static/tabbar/${item.name}${suffix}.png`,
        selectedIconPath: `static/tabbar/${item.name}${suffix}-active.png`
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
