export interface ApiResponse<T = unknown> {
  code: number
  message: string
  data: T
}

export interface UserInfo {
  id: number
  openid: string
  unionid: string | null
  nickname: string
  avatar_url: string
  created_at: string
  updated_at: string
}

export interface LoginResult {
  token: string
  user: UserInfo
}
