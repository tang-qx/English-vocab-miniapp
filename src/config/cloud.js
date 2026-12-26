// 可选云同步配置（spec.md §4.7）
// 本地存储是唯一可靠数据源；云同步首版默认关闭，任何异常静默降级本地。
// 如需启用：在微信云开发控制台开通环境后，将真实云环境 ID 填入 CLOUD_ENV_ID；
// 仅填写公开的环境 ID，禁止写入 AppSecret / API Key / token 等私有配置。

export const CLOUD_ENV_ID = ''

const PLACEHOLDER_IDS = new Set([
  'your-env-id', 'your_env_id', 'yourenvid', 'env-id', 'env_id',
  'todo', 'tbd', 'placeholder', 'changeme', 'change-me', 'change_me',
  'xxx', 'xxxx', 'none', 'null', 'false', 'example', 'demo'
])

export function normalizeCloudEnvId(value = CLOUD_ENV_ID) {
  return typeof value === 'string' ? value.trim() : ''
}

export function isPlaceholderCloudEnvId(value) {
  const id = normalizeCloudEnvId(value)
  if (!id) return false
  return PLACEHOLDER_IDS.has(id.toLowerCase()) ||
    /^(test|dummy|fake|your)[-_ ]?(env|id)/i.test(id)
}

export function isCloudConfigured(value = CLOUD_ENV_ID) {
  const id = normalizeCloudEnvId(value)
  return Boolean(id) && !isPlaceholderCloudEnvId(id)
}

export function isH5Runtime() {
  return typeof window !== 'undefined' && typeof document !== 'undefined'
}

export function isCloudSyncAvailable(value = CLOUD_ENV_ID) {
  // H5 不接入微信云开发；环境 ID 为空或占位时自动关闭云同步，绝不报错。
  if (isH5Runtime()) return false
  return isCloudConfigured(value)
}

export function getCloudConfig() {
  const envId = normalizeCloudEnvId()
  return {
    envId,
    configured: isCloudConfigured(),
    available: isCloudSyncAvailable(),
    platform: isH5Runtime() ? 'h5' : 'mp'
  }
}

export default {
  CLOUD_ENV_ID,
  normalizeCloudEnvId,
  isPlaceholderCloudEnvId,
  isCloudConfigured,
  isH5Runtime,
  isCloudSyncAvailable,
  getCloudConfig
}
