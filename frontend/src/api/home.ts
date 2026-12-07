import type { CheckinResult, HomeData, UndoCheckinResult } from '@/types/api'
import { request } from '@/utils/request'

export function getHome(): Promise<HomeData> {
  return request<HomeData>({
    url: '/api/home',
    showError: false
  })
}

export function createCheckin(habitId: number): Promise<CheckinResult> {
  return request<CheckinResult>({
    url: '/api/checkins',
    method: 'POST',
    data: { habit_id: habitId }
  })
}

export function undoCheckin(checkinId: number): Promise<UndoCheckinResult> {
  return request<UndoCheckinResult>({
    url: `/api/checkins/${checkinId}`,
    method: 'DELETE'
  })
}
