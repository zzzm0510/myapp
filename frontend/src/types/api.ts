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
  family_id: number | null
  need_onboarding: boolean
}

export interface FamilyBaby {
  name: string | null
  birthday: string | null
  gender: number | null
}

export interface FamilyMember {
  user_id: number
  nickname: string
  avatar_url: string
  role: string
  joined_at: string
}

export interface FamilyPet {
  id: number
  name: string
  species: string
  color: string
  growth_points: number
  stage: number
  stage_name: string
  next_stage_at: number | null
}

export interface FamilyMe {
  id: number
  name: string
  role: string
  baby: FamilyBaby | null
  pet: FamilyPet | null
  members: FamilyMember[]
}

export interface InviteInfo {
  code: string
  expires_at: string
}

export interface HabitItem {
  id: number
  name: string
  icon: string
  color: string
  sort_order: number
  active: boolean
}

export type PetColor = 'green' | 'orange' | 'blue'

export interface HomeFamily {
  id: number
  name: string
}

export interface HomeBaby {
  name: string | null
  birthday: string | null
  gender: number | null
}

export interface HomePet {
  id: number
  name: string
  species: string
  color: PetColor
  growth_points: number
  stage: number
  stage_name: string
  next_stage_at: number | null
}

export interface HomeHabit {
  id: number
  name: string
  icon: string
  color: string
  checked: boolean
}

export interface HomeToday {
  habits: HomeHabit[]
  checked_count: number
  total_count: number
  all_done: boolean
  bonus_granted: boolean
}

export interface HomeBadges {
  current_streak: number
  lit: number[]
}

export interface HomeData {
  family: HomeFamily
  baby: HomeBaby
  pet: HomePet
  today: HomeToday
  badges: HomeBadges
}

export interface CheckinGrowth {
  delta: number
  total: number
  stage: number
  stage_up: boolean
}

export interface CheckinResult {
  checkin_id: number
  growth: CheckinGrowth
  all_done: boolean
  bonus: number
  undo_expires_at: string
  already_checked: boolean
}

export interface UndoCheckinResult {
  growth: CheckinGrowth
  all_done: boolean
  bonus_revoked: number
}

export interface ArchiveSummary {
  month: string
  pet_name: string
  pet_color: PetColor
  stage: number
  stage_name: string
  checkins: number
  active_days: number
  longest_streak: number
}

export interface ArchiveDetail extends ArchiveSummary {
  days: string[]
  badges: number[]
}
