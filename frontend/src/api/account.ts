import { request } from '@/utils/request'

export function logoutAccount(): Promise<Record<string, never>> {
  return request<Record<string, never>>({
    url: '/api/account/logout',
    method: 'POST',
    showError: false
  })
}

export function deleteAccount(): Promise<Record<string, never>> {
  return request<Record<string, never>>({
    url: '/api/account',
    method: 'DELETE'
  })
}
