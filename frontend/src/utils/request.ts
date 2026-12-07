import { envConfig } from '@/config/env'
import type { ApiResponse } from '@/types/api'

const TOKEN_KEY = 'myapp_token'

export function getToken(): string {
  return (uni.getStorageSync(TOKEN_KEY) as string) || ''
}

export function setToken(token: string): void {
  uni.setStorageSync(TOKEN_KEY, token)
}

export function clearToken(): void {
  uni.removeStorageSync(TOKEN_KEY)
}

type HttpMethod = 'GET' | 'POST' | 'PUT' | 'DELETE'

export interface RequestOptions {
  url: string
  method?: HttpMethod
  data?: Record<string, unknown>
  auth?: boolean
  showError?: boolean
  loadingText?: string
}

export class ApiRequestError extends Error {
  code: number
  statusCode: number

  constructor(message: string, code: number, statusCode: number) {
    super(message)
    this.name = 'ApiRequestError'
    this.code = code
    this.statusCode = statusCode
  }
}

function redirectToLogin(): void {
  const pages = getCurrentPages()
  const current = pages[pages.length - 1]
  if (current?.route === 'pages/login/login') {
    return
  }
  uni.navigateTo({ url: '/pages/login/login' })
}

export function request<T>(options: RequestOptions): Promise<T> {
  const { url, method = 'GET', data, auth = true, showError = true, loadingText } = options

  if (loadingText) {
    uni.showLoading({ title: loadingText, mask: true })
  }

  return new Promise<T>((resolve, reject) => {
    const header: Record<string, string> = { 'Content-Type': 'application/json' }
    const token = getToken()
    if (auth && token) {
      header.Authorization = `Bearer ${token}`
    }

    uni.request({
      url: `${envConfig.baseURL}${url}`,
      method,
      data,
      timeout: envConfig.timeout,
      header,
      success: (res) => {
        const body = res.data as ApiResponse<T> | { detail?: string; message?: string }

        if (res.statusCode === 401) {
          clearToken()
          redirectToLogin()
          reject(new ApiRequestError('登录已过期，请重新登录', 1001, 401))
          return
        }

        if (res.statusCode < 200 || res.statusCode >= 300) {
          const errorBody = body as { code?: number; detail?: string; message?: string }
          const message = errorBody.message || errorBody.detail || `请求失败（${res.statusCode}）`
          if (showError) {
            uni.showToast({ title: message, icon: 'none' })
          }
          reject(new ApiRequestError(message, errorBody.code ?? res.statusCode, res.statusCode))
          return
        }

        const payload = body as ApiResponse<T>
        if (payload.code === 0) {
          resolve(payload.data)
          return
        }

        const message = payload.message || '请求失败'
        if (showError) {
          uni.showToast({ title: message, icon: 'none' })
        }
        reject(new ApiRequestError(message, payload.code, res.statusCode))
      },
      fail: (error) => {
        console.error('请求失败', `${envConfig.baseURL}${url}`, error)
        const message = error.errMsg.includes('timeout')
          ? '请求超时，请稍后重试'
          : error.errMsg.includes('domain')
            ? '请求域名未配置，请检查合法域名设置'
            : '网络异常，请检查网络或后端是否启动'
        if (showError) {
          uni.showToast({ title: message, icon: 'none' })
        }
        reject(new ApiRequestError(message, -1, 0))
      },
      complete: () => {
        if (loadingText) {
          uni.hideLoading()
        }
      }
    })
  })
}
