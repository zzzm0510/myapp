import { request } from '@/utils/request'

export interface HealthData {
  status: string
}

export function getHealth(): Promise<HealthData> {
  return request<HealthData>({
    url: '/api/health',
    auth: false
  })
}
