// 单词发音：有声词典接口 + uni.createInnerAudioContext
// 单实例复用；连续点击先 stop 再播放，避免叠音；异常静默降级，不影响学习流程
const VOICE_BASE = 'https://dict.youdao.com/dictvoice?audio='

let audioCtx = null
let lastWord = ''

function ensureCtx() {
  if (audioCtx) return audioCtx
  audioCtx = uni.createInnerAudioContext()
  // 静音键开启时也尽量发声
  try { audioCtx.obeyMuteSwitch = false } catch (e) {}
  audioCtx.onError(() => {
    // 静默降级：发音失败不影响答题/学习流程
  })
  audioCtx.onStop(() => {})
  audioCtx.onEnded(() => {})
  return audioCtx
}

export function buildVoiceUrl(word) {
  return `${VOICE_BASE}${encodeURIComponent(String(word || '').trim())}&type=2`
}

export function speakWord(word) {
  const w = String(word || '').trim()
  if (!w) return
  try {
    const ctx = ensureCtx()
    if (lastWord) {
      try { ctx.stop() } catch (e) {}
    }
    lastWord = w
    ctx.src = buildVoiceUrl(w)
    ctx.play()
  } catch (e) {
    // 静默降级
  }
}

export function stopSpeak() {
  if (!audioCtx) return
  try { audioCtx.stop() } catch (e) {}
  lastWord = ''
}

export function destroySpeak() {
  if (!audioCtx) return
  try { audioCtx.stop() } catch (e) {}
  try { audioCtx.destroy() } catch (e) {}
  audioCtx = null
  lastWord = ''
}
