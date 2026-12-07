import type { PetColor } from '@/types/api'

const PROFILE_KEY = 'myapp_profile'

export type FamilyMode = 'create' | 'join'

export interface OnboardingHabit {
  id: string
  name: string
  color: string
  active?: boolean
}

export interface OnboardingProfile {
  familyMode: FamilyMode
  familyName: string
  babyName: string
  babyBirthday: string
  babyGender: number
  inviteCode: string
  petName: string
  petColor: PetColor
  habits: OnboardingHabit[]
}

export function getOnboardingProfile(): OnboardingProfile | null {
  const value = uni.getStorageSync(PROFILE_KEY)
  if (!value || typeof value !== 'object') {
    return null
  }
  return value as OnboardingProfile
}

export function saveOnboardingProfile(profile: OnboardingProfile): void {
  uni.setStorageSync(PROFILE_KEY, profile)
}

export function clearOnboardingProfile(): void {
  uni.removeStorageSync(PROFILE_KEY)
}
