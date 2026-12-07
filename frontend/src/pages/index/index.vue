<template>
  <view class="home">
    <view class="home__top">
      <view class="avatar">{{ babyInitial }}</view>
      <view class="home__who">
        <text class="home__title">{{ babyName }}的成长空间</text>
        <text class="home__sub">今天也来照顾小芽龙吧</text>
      </view>
      <view class="home__family" hover-class="home__family--active" @tap="openFamily">家庭</view>
    </view>

    <view v-if="loadError" class="load-error">
      <text class="load-error__text">{{ loadError }}</text>
      <text class="load-error__retry" @tap="loadHome(false)">重试</text>
    </view>

    <view class="scene">
      <view class="scene__chips">
        <text class="chip chip--stage">{{ pet.stage_name }}</text>
        <text v-if="badgeText" class="chip chip--badge">{{ badgeText }}</text>
        <view class="scene__more" @tap="openPet">成长详情 ›</view>
      </view>

      <view class="scene__pet">
        <image
          :class="['scene__pet-img', { 'scene__pet-img--cheer': cheering }]"
          :src="petImage"
          mode="aspectFit"
        />
      </view>

      <text class="scene__name">{{ pet.name }}</text>
      <text class="scene__hint">{{ stageHint }}</text>

      <view class="growth">
        <view class="growth__head">
          <text class="growth__label">
            成长值 <text class="growth__value">{{ pet.growth_points }}</text>
          </text>
          <text class="growth__next">{{ nextText }}</text>
        </view>
        <view class="growth__bar">
          <view class="growth__fill" :style="{ width: `${growthPercent}%` }" />
        </view>
      </view>
    </view>

    <view class="tasks">
      <view class="tasks__head">
        <text class="tasks__title">今天的小任务</text>
        <text class="tasks__count">{{ today.checked_count }} / {{ today.total_count }}</text>
      </view>

      <view
        v-for="habit in today.habits"
        :key="habit.id"
        :class="['habit', { 'habit--done': habit.checked }]"
        hover-class="habit--active"
        :hover-stay-time="80"
        @tap="handleCheckin(habit)"
      >
        <view class="habit__icon" :style="{ backgroundColor: habitBackground(habit) }">
          <text class="habit__icon-text">{{ habit.name.slice(0, 1) }}</text>
        </view>
        <view class="habit__text">
          <text class="habit__name">{{ habit.name }}</text>
          <text class="habit__desc">{{ habit.checked ? '今天已完成' : '点一下喂宠物' }}</text>
        </view>
        <view :class="['habit__status', { 'habit__status--done': habit.checked }]">
          {{ habit.checked ? '已喂' : '打卡' }}
        </view>
      </view>

      <view v-if="!today.habits.length" class="empty" @tap="goHabits">
        <text class="empty__title">还没有启用的习惯</text>
        <text class="empty__desc">去「习惯」页添加一个吧</text>
        <text class="empty__link">去添加习惯 ›</text>
      </view>

      <view v-if="today.all_done" class="alldone">
        今天全部完成，额外获得 1 点成长值
      </view>
    </view>

    <view v-if="undoVisible" class="undo">
      <text class="undo__text">已喂 +{{ undoDelta }} 成长值</text>
      <view class="undo__btn" @tap="handleUndo">撤销 {{ undoSeconds }}s</view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, ref } from 'vue'
import { onPullDownRefresh, onShow } from '@dcloudio/uni-app'

import { createCheckin, getHome, undoCheckin } from '@/api/home'
import type {
  CheckinResult,
  HomeData,
  HomeHabit,
  UndoCheckinResult
} from '@/types/api'
import { showToast } from '@/utils/common'
import { getPetStage } from '@/utils/pet'
import {
  recordCheckin,
  revokeCheckin,
  saveGrowthPoints
} from '@/utils/records'

interface CheckinEffect {
  delta: number
  bonus: number
  stageUp: boolean
  checkinId: number
  undoSeconds: number
}

const HABIT_COLORS: Record<string, string> = {
  orange: '#FFE3C7',
  green: '#DDF4E6',
  blue: '#DCEEFF',
  yellow: '#FFF0C2'
}

function createEmptyHome(): HomeData {
  return {
    family: { id: 0, name: '我的家庭' },
    baby: { name: null, birthday: null, gender: null },
    pet: {
      id: 0,
      name: '小芽龙',
      species: 'dinosaur',
      color: 'green',
      growth_points: 0,
      stage: 1,
      stage_name: '幼崽',
      next_stage_at: 30
    },
    today: {
      habits: [],
      checked_count: 0,
      total_count: 0,
      all_done: false,
      bonus_granted: false
    },
    badges: { current_streak: 0, lit: [] }
  }
}

const home = ref<HomeData>(createEmptyHome())
const loading = ref(false)
const loadError = ref('')
const checkingId = ref<number | null>(null)
const cheering = ref(false)

const undoVisible = ref(false)
const undoDelta = ref(0)
const undoSeconds = ref(60)
const undoBonus = ref(false)
const lastHabitId = ref<number | null>(null)
const undoCheckinId = ref<number | null>(null)
const undoDeadline = ref(0)

let undoTimer: ReturnType<typeof setInterval> | null = null
let cheerTimer: ReturnType<typeof setTimeout> | null = null

const pet = computed(() => home.value.pet)
const today = computed(() => home.value.today)
const babyName = computed(() => home.value.baby.name || '宝宝')
const babyInitial = computed(() => babyName.value.slice(0, 1))

const badgeText = computed(() => {
  const { lit, current_streak } = home.value.badges
  if (lit.length) {
    return `${Math.max(...lit)} 天徽章`
  }
  if (current_streak > 0) {
    return `连续 ${current_streak} 天`
  }
  return ''
})

const stageMeta = computed(() => getPetStage(pet.value.growth_points))

const nextText = computed(() => {
  const next = stageMeta.value.next
  if (!next) {
    return '已经是最高阶段'
  }
  return `距离下一阶段 ${next - pet.value.growth_points}`
})

const stageHint = computed(() => {
  const next = stageMeta.value.next
  if (!next) {
    return `${pet.value.stage_name} · 已经成年啦`
  }
  return `${pet.value.stage_name} · 再收集 ${next - pet.value.growth_points} 点就长大啦`
})

const growthPercent = computed(() => {
  const meta = stageMeta.value
  if (!meta.next) {
    return 100
  }
  const span = meta.next - meta.min
  const value = ((pet.value.growth_points - meta.min) / span) * 100
  return Math.min(100, Math.max(0, Math.round(value)))
})

const petImage = computed(
  () => `/static/pets/pet_stage${pet.value.stage}_${pet.value.color}.svg`
)

function syncStage() {
  const meta = getPetStage(home.value.pet.growth_points)
  home.value.pet.stage = meta.stage
  home.value.pet.stage_name = meta.name
  home.value.pet.next_stage_at = meta.next
}

function refreshCounts() {
  const habits = home.value.today.habits
  const checked = habits.filter((item) => item.checked).length
  home.value.today.total_count = habits.length
  home.value.today.checked_count = checked
  home.value.today.all_done = habits.length > 0 && checked === habits.length
}

function habitBackground(habit: HomeHabit): string {
  return HABIT_COLORS[habit.color] || '#EFE7DA'
}

function secondsUntil(iso: string): number {
  const time = new Date(iso).getTime()
  if (Number.isNaN(time)) {
    return 60
  }
  return Math.max(1, Math.round((time - Date.now()) / 1000))
}

function playCheer() {
  cheering.value = true
  if (cheerTimer) {
    clearTimeout(cheerTimer)
  }
  cheerTimer = setTimeout(() => {
    cheering.value = false
  }, 650)
}

function clearUndoTimer() {
  if (undoTimer) {
    clearInterval(undoTimer)
    undoTimer = null
  }
}

function stopUndo() {
  clearUndoTimer()
  undoVisible.value = false
  undoCheckinId.value = null
  undoBonus.value = false
  undoDelta.value = 0
  lastHabitId.value = null
}

function startUndo(checkinId: number, delta: number, seconds: number) {
  clearUndoTimer()
  undoCheckinId.value = checkinId
  undoDelta.value = delta
  undoSeconds.value = seconds
  undoVisible.value = true
  undoDeadline.value = Date.now() + seconds * 1000
  undoTimer = setInterval(() => {
    const remain = Math.ceil((undoDeadline.value - Date.now()) / 1000)
    if (remain <= 0) {
      stopUndo()
    } else {
      undoSeconds.value = remain
    }
  }, 1000)
}

async function loadHome(silent = false) {
  if (loading.value) {
    return
  }
  loading.value = true
  try {
    const data = await getHome()
    home.value = data
    loadError.value = ''
  } catch (error) {
    console.error('加载首页失败', error)
    loadError.value = '首页加载失败，请检查网络后重试'
    if (!silent) {
      showToast('网络异常，已保留当前数据')
    }
  } finally {
    loading.value = false
  }
}

function applyServerCheckin(habit: HomeHabit, result: CheckinResult) {
  habit.checked = true
  home.value.pet.growth_points = result.growth.total
  home.value.pet.stage = result.growth.stage
  syncStage()
  if (result.bonus > 0) {
    home.value.today.bonus_granted = true
  }
  refreshCounts()
}

function applyServerUndo(result: UndoCheckinResult) {
  const habit = home.value.today.habits.find((item) => item.id === lastHabitId.value)
  if (habit) {
    habit.checked = false
  }
  home.value.pet.growth_points = result.growth.total
  home.value.pet.stage = result.growth.stage
  syncStage()
  if (result.bonus_revoked > 0) {
    home.value.today.bonus_granted = false
  }
  refreshCounts()
}

function afterCheckin(habit: HomeHabit, effect: CheckinEffect) {
  lastHabitId.value = habit.id
  undoBonus.value = effect.bonus > 0
  playCheer()
  startUndo(effect.checkinId, effect.delta, effect.undoSeconds)

  if (effect.stageUp) {
    showToast(`长大啦，进入${home.value.pet.stage_name}阶段`)
  } else if (effect.bonus > 0) {
    showToast('全部完成，额外 +1')
  } else {
    showToast(`+${Math.max(1, effect.delta)} 成长值`)
  }
}

async function handleCheckin(habit: HomeHabit) {
  if (habit.checked) {
    showToast('今天已经喂过啦')
    return
  }
  if (checkingId.value !== null) {
    return
  }

  checkingId.value = habit.id
  try {
    const result = await createCheckin(habit.id)
    if (result.already_checked) {
      habit.checked = true
      refreshCounts()
      showToast('今天已经喂过啦')
      return
    }
    applyServerCheckin(habit, result)
    recordCheckin({
      name: home.value.pet.name,
      color: home.value.pet.color,
      growthPoints: result.growth.total
    })
    saveGrowthPoints(result.growth.total)
    afterCheckin(habit, {
      delta: result.growth.delta,
      bonus: result.bonus,
      stageUp: result.growth.stage_up,
      checkinId: result.checkin_id,
      undoSeconds: secondsUntil(result.undo_expires_at)
    })
  } catch (error) {
    console.error('打卡失败', error)
  } finally {
    checkingId.value = null
  }
}

function handleUndo() {
  const checkinId = undoCheckinId.value
  if (checkinId === null) {
    return
  }

  uni.showModal({
    title: '撤销打卡',
    content: '撤销后本次成长值会退回，确定撤销吗？',
    success: async (res) => {
      if (!res.confirm) {
        return
      }
      try {
        const result = await undoCheckin(checkinId)
        applyServerUndo(result)
        revokeCheckin(result.growth.total)
        saveGrowthPoints(result.growth.total)
        showToast('已撤销')
      } catch (error) {
        console.error('撤销失败', error)
      } finally {
        stopUndo()
      }
    }
  })
}

function openFamily() {
  uni.navigateTo({ url: '/pages/family/index' })
}

function goHabits() {
  uni.switchTab({ url: '/pages/habits/index' })
}

function openPet() {
  uni.navigateTo({ url: '/pages/pet/index' })
}

onShow(() => {
  loadHome(true)
})

onPullDownRefresh(async () => {
  await loadHome(false)
  uni.stopPullDownRefresh()
})

onBeforeUnmount(() => {
  clearUndoTimer()
  if (cheerTimer) {
    clearTimeout(cheerTimer)
  }
})
</script>

<style lang="scss">
.home {
  min-height: 100vh;
  padding: 24rpx 32rpx 60rpx;
  box-sizing: border-box;
  background-color: #fff9f0;

  &__top {
    display: flex;
    align-items: center;
    padding: 8rpx 4rpx 28rpx;
  }

  &__who {
    flex: 1;
    min-width: 0;
    margin-left: 20rpx;
  }

  &__title {
    display: block;
    font-size: 36rpx;
    font-weight: 600;
    color: #2f2a24;
  }

  &__sub {
    display: block;
    margin-top: 8rpx;
    font-size: 24rpx;
    color: #8c8275;
  }

  &__family {
    flex: none;
    padding: 12rpx 24rpx;
    font-size: 24rpx;
    color: #8c8275;
    background-color: #ffffff;
    border: 2rpx solid #f1e7d9;
    border-radius: 999rpx;

    &--active {
      background-color: #f6eee1;
    }
  }
}

.avatar {
  display: flex;
  flex: none;
  align-items: center;
  justify-content: center;
  width: 84rpx;
  height: 84rpx;
  font-size: 34rpx;
  font-weight: 600;
  color: #b0713a;
  background-color: #ffe3c7;
  border-radius: 50%;
}

.load-error {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 24rpx;
  padding: 20rpx 24rpx;
  background-color: #fff1ec;
  border-radius: 20rpx;

  &__text {
    flex: 1;
    font-size: 24rpx;
    color: #e5533d;
  }

  &__retry {
    flex: none;
    margin-left: 16rpx;
    font-size: 24rpx;
    font-weight: 600;
    color: #2e9b60;
  }
}

.scene {
  padding: 28rpx 32rpx 32rpx;
  background-color: #ffffff;
  border-radius: 32rpx;
  box-shadow: 0 8rpx 24rpx rgba(76, 60, 34, 0.08);

  &__chips {
    display: flex;
    align-items: center;
    gap: 12rpx;
  }

  &__more {
    margin-left: auto;
    font-size: 22rpx;
    font-weight: 600;
    color: #2e9b60;
  }

  &__pet {
    display: flex;
    align-items: flex-end;
    justify-content: center;
    height: 400rpx;
    margin-top: 8rpx;
  }

  &__pet-img {
    width: 380rpx;
    height: 380rpx;
  }

  &__pet-img--cheer {
    animation: pet-cheer 0.65s ease;
  }

  &__name {
    display: block;
    font-size: 34rpx;
    font-weight: 600;
    color: #2f2a24;
    text-align: center;
  }

  &__hint {
    display: block;
    margin-top: 8rpx;
    font-size: 24rpx;
    color: #8c8275;
    text-align: center;
  }
}

.chip {
  padding: 8rpx 20rpx;
  font-size: 22rpx;
  font-weight: 600;
  border-radius: 999rpx;

  &--stage {
    color: #2e9b60;
    background-color: #eaf9f0;
  }

  &--badge {
    color: #b0713a;
    background-color: #fff3d6;
  }
}

.growth {
  margin-top: 32rpx;

  &__head {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  &__label {
    flex: 1;
    font-size: 26rpx;
    color: #8c8275;
  }

  &__value {
    font-size: 34rpx;
    font-weight: 600;
    color: #2f2a24;
  }

  &__next {
    flex: none;
    margin-left: 16rpx;
    font-size: 22rpx;
    color: #b0a595;
    text-align: right;
  }

  &__bar {
    height: 16rpx;
    margin-top: 16rpx;
    overflow: hidden;
    background-color: #f1e7d9;
    border-radius: 999rpx;
  }

  &__fill {
    height: 100%;
    background-color: #3bb273;
    border-radius: 999rpx;
    transition: width 0.4s ease;
  }
}

.tasks {
  margin-top: 32rpx;

  &__head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 4rpx 20rpx;
  }

  &__title {
    font-size: 30rpx;
    font-weight: 600;
    color: #2f2a24;
  }

  &__count {
    font-size: 24rpx;
    color: #8c8275;
  }
}

.habit {
  display: flex;
  align-items: center;
  padding: 24rpx;
  margin-bottom: 20rpx;
  background-color: #ffffff;
  border: 2rpx solid transparent;
  border-radius: 28rpx;
  box-shadow: 0 6rpx 18rpx rgba(76, 60, 34, 0.06);

  &--active {
    background-color: #fdf8f0;
  }

  &--done {
    background-color: #f3fbf6;
    border-color: #d5efe0;
    box-shadow: none;
  }

  &__icon {
    display: flex;
    flex: none;
    align-items: center;
    justify-content: center;
    width: 76rpx;
    height: 76rpx;
    border-radius: 22rpx;
  }

  &__icon-text {
    font-size: 30rpx;
    font-weight: 600;
    color: #2f2a24;
  }

  &__text {
    flex: 1;
    min-width: 0;
    margin-left: 20rpx;
  }

  &__name {
    display: block;
    font-size: 30rpx;
    font-weight: 600;
    color: #2f2a24;
  }

  &__desc {
    display: block;
    margin-top: 6rpx;
    font-size: 22rpx;
    color: #8c8275;
  }

  &__status {
    flex: none;
    min-width: 108rpx;
    padding: 14rpx 0;
    font-size: 24rpx;
    font-weight: 600;
    color: #ffffff;
    text-align: center;
    background-color: #3bb273;
    border-radius: 999rpx;

    &--done {
      color: #2e9b60;
      background-color: #eaf9f0;
    }
  }
}

.empty {
  padding: 56rpx 32rpx;
  text-align: center;
  background-color: #ffffff;
  border-radius: 28rpx;

  &__title {
    display: block;
    font-size: 28rpx;
    font-weight: 600;
    color: #2f2a24;
  }

  &__desc {
    display: block;
    margin-top: 12rpx;
    font-size: 24rpx;
    color: #8c8275;
  }

  &__link {
    display: block;
    margin-top: 16rpx;
    font-size: 24rpx;
    font-weight: 600;
    color: #2e9b60;
  }
}

.alldone {
  padding: 24rpx;
  font-size: 26rpx;
  color: #2e9b60;
  text-align: center;
  background-color: #eaf9f0;
  border-radius: 24rpx;
}

.undo {
  position: fixed;
  right: 32rpx;
  bottom: calc(env(safe-area-inset-bottom) + 24rpx);
  left: 32rpx;
  z-index: 20;
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 92rpx;
  padding: 0 20rpx 0 32rpx;
  background-color: #2f2a24;
  border-radius: 999rpx;
  box-shadow: 0 10rpx 30rpx rgba(47, 42, 36, 0.28);

  &__text {
    font-size: 26rpx;
    color: #ffffff;
  }

  &__btn {
    padding: 12rpx 24rpx;
    font-size: 24rpx;
    font-weight: 600;
    color: #2f2a24;
    background-color: #ffd166;
    border-radius: 999rpx;
  }
}

@keyframes pet-cheer {
  0% {
    transform: translateY(0) scale(1);
  }

  30% {
    transform: translateY(-18rpx) scale(1.04);
  }

  60% {
    transform: translateY(4rpx) scale(0.99);
  }

  100% {
    transform: translateY(0) scale(1);
  }
}
</style>
