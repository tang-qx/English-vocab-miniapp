// 可选云同步：默认关闭 + 预留接口，首版不打通，任何异常静默降级（spec.md §4.7）
import defaultRepository from './repository.js'

export function createCloudSync(repository = defaultRepository, callCloud = null) {
  function isEnabled() {
    try {
      const settings = repository.getSettings()
      return Boolean(settings && settings.cloudSyncEnabled === true)
    } catch {
      return false
    }
  }

  function setEnabled(enabled) {
    try {
      repository.setSettings({ cloudSyncEnabled: Boolean(enabled) })
      return isEnabled()
    } catch {
      return false
    }
  }

  async function push() {
    try {
      if (!isEnabled()) return { ok: true, skipped: 'disabled' }
      if (typeof callCloud === 'function') {
        return { ok: true, result: await callCloud('push', repository) }
      }
      // 预留云函数 hook（首版不打通）：
      // const res = await uni.cloud.callFunction({
      //   name: 'syncVocab',
      //   data: { action: 'push', payload: { progress, records, summaries, settings, meta } }
      // })
      // return { ok: true, result: res.result }
      return { ok: true, skipped: 'stub' }
    } catch {
      return { ok: false, skipped: 'error' }
    }
  }

  async function pull() {
    try {
      if (!isEnabled()) return { ok: true, skipped: 'disabled' }
      if (typeof callCloud === 'function') {
        return { ok: true, result: await callCloud('pull', repository) }
      }
      // 预留云函数 hook（首版不打通）：
      // const res = await uni.cloud.callFunction({
      //   name: 'syncVocab',
      //   data: { action: 'pull' }
      // })
      // return { ok: true, result: res.result }
      return { ok: true, skipped: 'stub' }
    } catch {
      return { ok: false, skipped: 'error' }
    }
  }

  return { isEnabled, setEnabled, push, pull }
}

const defaultCloudSync = createCloudSync(defaultRepository)

export const {
  isEnabled,
  setEnabled,
  push,
  pull
} = defaultCloudSync

export default defaultCloudSync
