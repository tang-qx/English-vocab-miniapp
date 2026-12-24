// 可选云同步云函数占位（首版不打通，仅预留）
// 本地存储为唯一可靠数据源；开启云同步后，src/storage/cloudSync.js 可调用本函数。
const cloud = require('wx-server-sdk')
cloud.init({ env: cloud.DYNAMIC_CURRENT_ENV })

exports.main = async (event) => {
  const { action = 'status' } = event || {}
  const wxContext = cloud.getWXContext()
  return {
    ok: true,
    stub: true,
    action,
    openid: wxContext.OPENID,
    message: 'cloud sync placeholder; local storage is authoritative'
  }
}
