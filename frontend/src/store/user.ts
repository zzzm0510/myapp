import { computed, ref } from 'vue'
import { defineStore } from 'pinia'

import { getMe, loginWithCode } from '@/api/auth'
import type { LoginResult, UserInfo } from '@/types/api'
import { clearToken, getToken, setToken } from '@/utils/request'

export const useUserStore = defineStore('user', () => {
  const token = ref(getToken())
  const user = ref<UserInfo | null>(null)
  const isLoggedIn = computed(() => Boolean(token.value))

  async function login(): Promise<LoginResult> {
    const loginRes = await new Promise<UniApp.LoginRes>((resolve, reject) => {
      uni.login({
        provider: 'weixin',
        success: resolve,
        fail: (error) => reject(new Error(error.errMsg || '微信登录失败'))
      })
    })

    if (!loginRes.code) {
      throw new Error('获取微信登录凭证失败')
    }

    const result = await loginWithCode(loginRes.code)
    token.value = result.token
    setToken(result.token)
    user.value = result.user
    return result
  }

  async function fetchMe(): Promise<UserInfo | null> {
    if (!token.value) {
      return null
    }
    user.value = await getMe()
    return user.value
  }

  function logout(): void {
    token.value = ''
    user.value = null
    clearToken()
  }

  return {
    token,
    user,
    isLoggedIn,
    login,
    fetchMe,
    logout
  }
})
