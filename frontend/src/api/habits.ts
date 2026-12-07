import type { HabitItem } from '@/types/api'
import { request } from '@/utils/request'

export interface HabitCreatePayload {
  name: string
  icon?: string
  color?: string
}

export interface HabitUpdatePayload {
  name?: string
  icon?: string
  color?: string
  sort_order?: number
  active?: boolean
}

export function listHabits(silent = false): Promise<HabitItem[]> {
  return request<HabitItem[]>({
    url: '/api/habits',
    showError: !silent
  })
}

export function createHabit(payload: HabitCreatePayload): Promise<HabitItem> {
  return request<HabitItem>({
    url: '/api/habits',
    method: 'POST',
    data: payload as unknown as Record<string, unknown>
  })
}

export function updateHabit(
  habitId: number,
  payload: HabitUpdatePayload
): Promise<HabitItem> {
  return request<HabitItem>({
    url: `/api/habits/${habitId}`,
    method: 'PUT',
    data: payload as Record<string, unknown>
  })
}

export function deleteHabit(habitId: number): Promise<Record<string, never>> {
  return request<Record<string, never>>({
    url: `/api/habits/${habitId}`,
    method: 'DELETE'
  })
}
