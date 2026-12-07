import type {
  FamilyBaby,
  FamilyMe,
  FamilyPet,
  InviteInfo
} from '@/types/api'
import { request } from '@/utils/request'

export interface FamilyBabyInput {
  name?: string | null
  birthday?: string | null
  gender?: number | null
}

export interface CreateFamilyPayload {
  name: string
  baby?: FamilyBabyInput | null
  pet_name?: string
  pet_color?: 'green' | 'orange' | 'blue'
}

export interface PetUpdatePayload {
  name?: string
  color?: 'green' | 'orange' | 'blue'
}

export function getFamilyMe(silent = true): Promise<FamilyMe> {
  return request<FamilyMe>({
    url: '/api/families/me',
    showError: !silent
  })
}

export function createFamily(payload: CreateFamilyPayload): Promise<FamilyMe> {
  return request<FamilyMe>({
    url: '/api/families',
    method: 'POST',
    data: payload as unknown as Record<string, unknown>
  })
}

export function joinFamily(code: string): Promise<FamilyMe> {
  return request<FamilyMe>({
    url: '/api/families/join',
    method: 'POST',
    data: { code }
  })
}

export function updateBaby(payload: FamilyBabyInput): Promise<FamilyBaby> {
  return request<FamilyBaby>({
    url: '/api/families/me/baby',
    method: 'PUT',
    data: payload as Record<string, unknown>
  })
}

export function updatePet(payload: PetUpdatePayload): Promise<FamilyPet> {
  return request<FamilyPet>({
    url: '/api/families/me/pet',
    method: 'PUT',
    data: payload as Record<string, unknown>
  })
}

export function createInvite(): Promise<InviteInfo> {
  return request<InviteInfo>({
    url: '/api/families/invites',
    method: 'POST'
  })
}

export function transferOwner(userId: number): Promise<FamilyMe> {
  return request<FamilyMe>({
    url: '/api/families/transfer',
    method: 'POST',
    data: { user_id: userId }
  })
}

export function removeMember(userId: number): Promise<Record<string, never>> {
  return request<Record<string, never>>({
    url: `/api/families/members/${userId}`,
    method: 'DELETE'
  })
}

export function leaveFamily(): Promise<Record<string, never>> {
  return request<Record<string, never>>({
    url: '/api/families/me/membership',
    method: 'DELETE'
  })
}

export function dissolveFamily(): Promise<Record<string, never>> {
  return request<Record<string, never>>({
    url: '/api/families/me',
    method: 'DELETE'
  })
}
