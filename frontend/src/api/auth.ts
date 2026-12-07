import type { LoginResult, UserInfo } from '@/types/api'
import { request } from '@/utils/request'

export function loginWithCode(code: string): Promise<LoginResult> {
  return request<LoginResult>({
    url: '/api/auth/login',
    method: 'POST',
    data: { code },
    auth: false
  })
}

export function getMe(): Promise<UserInfo> {
  return request<UserInfo>({
    url: '/api/auth/me'
  })
}
