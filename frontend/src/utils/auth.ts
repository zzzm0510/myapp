import { getToken } from '@/utils/request'

/** 未登录时跳转登录页并返回 false，已登录返回 true。 */
export function ensureLogin(): boolean {
  if (getToken()) {
    return true
  }
  uni.navigateTo({ url: '/pages/login/login' })
  return false
}
