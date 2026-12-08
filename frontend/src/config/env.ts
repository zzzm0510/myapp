type AppEnv = 'development' | 'production'

interface EnvConfig {
  baseURL: string
  timeout: number
}

const env: AppEnv = process.env.NODE_ENV === 'production' ? 'production' : 'development'

const envMap: Record<AppEnv, EnvConfig> = {
  development: {
    baseURL: 'http://127.0.0.1:8008',
    timeout: 10000
  },
  production: {
    // 构建时由 frontend/.env.production 中的 VITE_API_BASE_URL 注入
    baseURL: import.meta.env.VITE_API_BASE_URL || 'https://api.zhuyunchuan.com',
    timeout: 10000
  }
}

export const envConfig = envMap[env]
export const isDev = env === 'development'
