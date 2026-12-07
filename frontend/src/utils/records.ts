import type { PetColor } from '@/types/api'
import { formatDate } from '@/utils/common'

const STATS_KEY = 'myapp_month_stats'
const GROWTH_KEY = 'myapp_growth_points'
const CHECKS_KEY = 'myapp_today_checks'

export interface MonthStats {
  month: string
  checkins: number
  days: Record<string, number>
  longestStreak: number
  growthPoints: number
  petName: string
  petColor: PetColor
}

type StatsMap = Record<string, MonthStats>

interface TodayChecks {
  date: string
  ids: string[]
}

function currentDate(): string {
  return formatDate(new Date(), 'YYYY-MM-DD')
}

function currentMonth(): string {
  return formatDate(new Date(), 'YYYY-MM')
}

function createStats(month: string): MonthStats {
  return {
    month,
    checkins: 0,
    days: {},
    longestStreak: 0,
    growthPoints: 0,
    petName: '',
    petColor: 'green'
  }
}

function loadStatsMap(): StatsMap {
  const saved = uni.getStorageSync(STATS_KEY)
  if (!saved || typeof saved !== 'object' || Array.isArray(saved)) {
    return {}
  }
  return saved as StatsMap
}

function saveStatsMap(map: StatsMap): void {
  uni.setStorageSync(STATS_KEY, map)
}

function calcLongestStreak(days: Record<string, number>): number {
  const dates = Object.keys(days)
    .filter((date) => (days[date] || 0) > 0)
    .sort()
  let longest = 0
  let current = 0
  let previous = 0
  dates.forEach((date) => {
    const time = new Date(`${date}T00:00:00`).getTime()
    if (previous && time - previous === 86400000) {
      current += 1
    } else {
      current = 1
    }
    if (current > longest) {
      longest = current
    }
    previous = time
  })
  return longest
}

export function getMonthStats(month = currentMonth()): MonthStats {
  const map = loadStatsMap()
  return map[month] || createStats(month)
}

export function getMonthHistory(): MonthStats[] {
  const map = loadStatsMap()
  const current = currentMonth()
  return Object.keys(map)
    .filter((month) => month !== current)
    .sort((a, b) => (a < b ? 1 : -1))
    .map((month) => map[month])
    .filter((item): item is MonthStats => Boolean(item))
}

export function getActiveDays(stats: MonthStats): number {
  return Object.keys(stats.days).filter((date) => (stats.days[date] || 0) > 0).length
}

export function recordCheckin(snapshot: {
  name: string
  color: PetColor
  growthPoints: number
}): MonthStats {
  const map = loadStatsMap()
  const month = currentMonth()
  const stats = map[month] || createStats(month)
  const today = currentDate()

  stats.checkins += 1
  stats.days[today] = (stats.days[today] || 0) + 1
  stats.longestStreak = calcLongestStreak(stats.days)
  stats.growthPoints = snapshot.growthPoints
  stats.petName = snapshot.name
  stats.petColor = snapshot.color

  map[month] = stats
  saveStatsMap(map)
  return stats
}

export function revokeCheckin(growthPoints: number): void {
  const map = loadStatsMap()
  const month = currentMonth()
  const stats = map[month]
  if (!stats) {
    return
  }

  const today = currentDate()
  const count = stats.days[today] || 0
  if (count > 0) {
    stats.checkins = Math.max(0, stats.checkins - 1)
    if (count <= 1) {
      delete stats.days[today]
    } else {
      stats.days[today] = count - 1
    }
  }
  stats.longestStreak = calcLongestStreak(stats.days)
  stats.growthPoints = Math.max(0, growthPoints)

  map[month] = stats
  saveStatsMap(map)
}

export function updatePetSnapshot(name: string, color: PetColor): void {
  const map = loadStatsMap()
  const month = currentMonth()
  const stats = map[month]
  if (!stats) {
    return
  }
  stats.petName = name
  stats.petColor = color
  map[month] = stats
  saveStatsMap(map)
}

export function getGrowthPoints(): number {
  const value = uni.getStorageSync(GROWTH_KEY)
  return typeof value === 'number' && Number.isFinite(value) ? value : 0
}

export function saveGrowthPoints(points: number): void {
  uni.setStorageSync(GROWTH_KEY, Math.max(0, Math.floor(points)))
}

export function getTodayChecks(): string[] {
  const saved = uni.getStorageSync(CHECKS_KEY)
  if (!saved || typeof saved !== 'object') {
    return []
  }
  const value = saved as TodayChecks
  if (value.date !== currentDate() || !Array.isArray(value.ids)) {
    return []
  }
  return value.ids
}

export function saveTodayChecks(ids: string[]): void {
  uni.setStorageSync(CHECKS_KEY, { date: currentDate(), ids })
}

export function clearRecords(): void {
  uni.removeStorageSync(STATS_KEY)
  uni.removeStorageSync(GROWTH_KEY)
  uni.removeStorageSync(CHECKS_KEY)
}
