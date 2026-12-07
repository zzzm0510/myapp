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
    // 上线前替换为已备案的 HTTPS 域名
    baseURL: 'https://api.example.com',
    timeout: 10000
  }
}

export const envConfig = envMap[env]
export const isDev = env === 'development'
