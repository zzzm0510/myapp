<template>
  <view class="habits">
    <view class="habits__head">
      <view class="habits__copy">
        <text class="habits__title">习惯管理</text>
        <text class="habits__desc">最多 5 个，停用后首页不再展示，历史记录保留。</text>
      </view>
      <view
        :class="['add', { 'add--disabled': isFull }]"
        hover-class="add--active"
        @tap="openSheet"
      >
        +
      </view>
    </view>

    <view v-if="habits.length" class="list">
      <view v-for="habit in habits" :key="habit.id" class="habit">
        <view class="habit__icon" :style="{ backgroundColor: iconBackground(habit) }">
          <text class="habit__icon-text">{{ habit.name.slice(0, 1) }}</text>
        </view>
        <view class="habit__info">
          <text class="habit__name">{{ habit.name }}</text>
          <text class="habit__status">{{ isActive(habit) ? '首页展示中' : '已停用' }}</text>
        </view>
        <view class="habit__edit" @tap="openActions(habit)">编辑</view>
        <view
          :class="['switch', { 'switch--on': isActive(habit) }]"
          @tap="toggleActive(habit)"
        >
          <view class="switch__knob" />
        </view>
      </view>
    </view>

    <view v-else class="empty">
      <text class="empty__title">还没有习惯</text>
      <text class="empty__desc">添加 1 个习惯，开始喂养小芽龙。</text>
      <view class="empty__btn" @tap="openSheet">添加第一个习惯</view>
    </view>

    <text class="habits__hint">点击「编辑」可重命名、排序或删除。</text>

    <view v-if="sheetVisible" class="mask" @tap="closeSheet" />
    <view v-if="sheetVisible" class="sheet">
      <view class="sheet__bar" />
      <view class="sheet__head">
        <text class="sheet__title">添加习惯</text>
        <text class="sheet__count">{{ habits.length }} / 5</text>
      </view>
      <text class="sheet__desc">选择一个模板，或自己写一个。</text>

      <view class="templates">
        <view
          v-for="template in HABIT_TEMPLATES"
          :key="template.name"
          :class="['template', { 'template--used': isNameUsed(template.name) }]"
          @tap="addTemplate(template)"
        >
          {{ template.name }}
        </view>
      </view>

      <view class="custom">
        <input
          v-model="customName"
          class="custom__input"
          maxlength="8"
          placeholder="自定义习惯名称"
          placeholder-class="custom__placeholder"
        />
        <view class="custom__btn" @tap="addCustom">添加</view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'

import {
  createHabit,
  deleteHabit,
  listHabits,
  updateHabit
} from '@/api/habits'
import type { HabitItem } from '@/types/api'
import { showToast } from '@/utils/common'
import { ApiRequestError } from '@/utils/request'

interface HabitTemplate {
  name: string
  color: string
}

const MAX_HABITS = 5

const HABIT_TEMPLATES: HabitTemplate[] = [
  { name: '好好吃饭', color: 'orange' },
  { name: '自己上厕所', color: 'green' },
  { name: '收玩具', color: 'blue' },
  { name: '按时睡觉', color: 'yellow' },
  { name: '自己穿鞋', color: 'green' },
  { name: '自己刷牙', color: 'blue' }
]

const HABIT_COLORS: Record<string, string> = {
  orange: '#FFE3C7',
  green: '#DDF4E6',
  blue: '#DCEEFF',
  yellow: '#FFF0C2'
}

const CUSTOM_COLORS = ['orange', 'green', 'blue', 'yellow']

const habits = ref<HabitItem[]>([])
const sheetVisible = ref(false)
const customName = ref('')

const isFull = computed(() => habits.value.length >= MAX_HABITS)

async function loadHabits() {
  try {
    habits.value = await listHabits()
  } catch (error) {
    if (error instanceof ApiRequestError && error.code === 1002) {
      uni.reLaunch({ url: '/pages/onboarding/index' })
      return
    }
    console.error('加载习惯失败', error)
  }
}

function isActive(habit: HabitItem): boolean {
  return habit.active
}

function iconBackground(habit: HabitItem): string {
  return HABIT_COLORS[habit.color] || '#EFE7DA'
}

function isNameUsed(name: string): boolean {
  return habits.value.some((item) => item.name === name)
}

function openSheet() {
  if (isFull.value) {
    showToast('最多添加 5 个习惯')
    return
  }
  sheetVisible.value = true
}

function closeSheet() {
  sheetVisible.value = false
  customName.value = ''
}

async function addTemplate(template: HabitTemplate) {
  if (isFull.value) {
    showToast('最多添加 5 个习惯')
    return
  }
  if (isNameUsed(template.name)) {
    showToast('这个习惯已经添加过啦')
    return
  }
  try {
    await createHabit({
      name: template.name,
      icon: template.name,
      color: template.color
    })
    await loadHabits()
    showToast(`已添加「${template.name}」`)
  } catch (error) {
    console.error('添加习惯失败', error)
  }
}

async function addCustom() {
  const name = customName.value.trim()
  if (!name) {
    showToast('请输入习惯名称')
    return
  }
  if (isFull.value) {
    showToast('最多添加 5 个习惯')
    return
  }
  if (isNameUsed(name)) {
    showToast('这个习惯已经添加过啦')
    return
  }

  try {
    await createHabit({
      name,
      icon: 'custom',
      color: CUSTOM_COLORS[habits.value.length % CUSTOM_COLORS.length]
    })
    await loadHabits()
    closeSheet()
    showToast('已添加')
  } catch (error) {
    console.error('添加习惯失败', error)
  }
}

function toggleActive(habit: HabitItem) {
  if (isActive(habit)) {
    uni.showModal({
      title: '停用习惯',
      content: '停用后首页不再展示，历史记录会保留。',
      confirmColor: '#E5533D',
      success: async (res) => {
        if (!res.confirm) {
          return
        }
        try {
          await updateHabit(habit.id, { active: false })
          habit.active = false
          showToast('已停用')
        } catch (error) {
          console.error('停用习惯失败', error)
        }
      }
    })
    return
  }

  updateHabit(habit.id, { active: true })
    .then(() => {
      habit.active = true
      showToast('已启用')
    })
    .catch((error) => {
      console.error('启用习惯失败', error)
    })
}

async function moveHabit(index: number, offset: number) {
  const target = index + offset
  if (target < 0 || target >= habits.value.length) {
    return
  }
  const list = [...habits.value]
  const [item] = list.splice(index, 1)
  if (!item) {
    return
  }
  list.splice(target, 0, item)
  habits.value = list

  try {
    await Promise.all(
      list.map((habit, position) =>
        updateHabit(habit.id, { sort_order: position + 1 })
      )
    )
    showToast(offset < 0 ? '已上移' : '已下移')
  } catch (error) {
    console.error('调整顺序失败', error)
  } finally {
    await loadHabits()
  }
}

function renameHabit(habit: HabitItem) {
  uni.showModal({
    title: '重命名习惯',
    editable: true,
    content: habit.name,
    placeholderText: '请输入 1–8 个字',
    success: async (res) => {
      if (!res.confirm) {
        return
      }
      const content = (res as { content?: string }).content
      const name = (content || '').trim()
      if (!name) {
        showToast('请输入习惯名称')
        return
      }
      if (name.length > 8) {
        showToast('名称最多 8 个字')
        return
      }
      if (habits.value.some((item) => item.id !== habit.id && item.name === name)) {
        showToast('这个习惯已经存在啦')
        return
      }

      try {
        await updateHabit(habit.id, { name })
        habit.name = name
        showToast('已重命名')
      } catch (error) {
        console.error('重命名习惯失败', error)
      }
    }
  })
}

function confirmDelete(habit: HabitItem) {
  uni.showModal({
    title: '删除习惯',
    content: `确定删除「${habit.name}」吗？历史打卡记录会保留。`,
    confirmColor: '#E5533D',
    success: async (res) => {
      if (!res.confirm) {
        return
      }
      try {
        await deleteHabit(habit.id)
        await loadHabits()
        showToast('已删除')
      } catch (error) {
        console.error('删除习惯失败', error)
      }
    }
  })
}

function openActions(habit: HabitItem) {
  const index = habits.value.findIndex((item) => item.id === habit.id)
  const actions: Array<{ label: string; run: () => void }> = []

  if (index > 0) {
    actions.push({ label: '上移', run: () => moveHabit(index, -1) })
  }
  if (index >= 0 && index < habits.value.length - 1) {
    actions.push({ label: '下移', run: () => moveHabit(index, 1) })
  }
  actions.push({ label: '重命名', run: () => renameHabit(habit) })
  actions.push({ label: '删除', run: () => confirmDelete(habit) })

  uni.showActionSheet({
    itemList: actions.map((item) => item.label),
    success: (res) => {
      const action = actions[res.tapIndex]
      if (action) {
        action.run()
      }
    }
  })
}

onShow(() => {
  void loadHabits()
})
</script>

<style lang="scss">
.habits {
  min-height: 100vh;
  padding: 24rpx 32rpx 60rpx;
  box-sizing: border-box;
  background-color: #fff9f0;

  &__head {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    padding: 8rpx 4rpx 28rpx;
  }

  &__copy {
    flex: 1;
    min-width: 0;
  }

  &__title {
    display: block;
    font-size: 40rpx;
    font-weight: 600;
    color: #2f2a24;
  }

  &__desc {
    display: block;
    margin-top: 12rpx;
    font-size: 24rpx;
    line-height: 1.6;
    color: #8c8275;
  }

  &__hint {
    display: block;
    margin-top: 24rpx;
    font-size: 22rpx;
    color: #b0a595;
    text-align: center;
  }
}

.add {
  display: flex;
  flex: none;
  align-items: center;
  justify-content: center;
  width: 76rpx;
  height: 76rpx;
  margin-left: 20rpx;
  font-size: 44rpx;
  font-weight: 400;
  line-height: 1;
  color: #ffffff;
  background-color: #3bb273;
  border-radius: 50%;

  &--active {
    background-color: #2e9b60;
  }

  &--disabled {
    opacity: 0.4;
  }
}

.list {
  display: flex;
  flex-direction: column;
  gap: 20rpx;
}

.habit {
  display: flex;
  align-items: center;
  padding: 24rpx;
  background-color: #ffffff;
  border-radius: 28rpx;
  box-shadow: 0 6rpx 18rpx rgba(76, 60, 34, 0.06);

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

  &__info {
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

  &__status {
    display: block;
    margin-top: 6rpx;
    font-size: 22rpx;
    color: #8c8275;
  }

  &__edit {
    flex: none;
    padding: 10rpx 16rpx;
    margin-right: 16rpx;
    font-size: 24rpx;
    font-weight: 600;
    color: #2e9b60;
  }
}

.switch {
  position: relative;
  flex: none;
  width: 92rpx;
  height: 52rpx;
  padding: 4rpx;
  box-sizing: border-box;
  background-color: #eaddcf;
  border-radius: 999rpx;
  transition: background-color 0.2s ease;

  &__knob {
    width: 44rpx;
    height: 44rpx;
    background-color: #ffffff;
    border-radius: 50%;
    box-shadow: 0 2rpx 6rpx rgba(47, 42, 36, 0.18);
    transition: transform 0.2s ease;
  }

  &--on {
    background-color: #3bb273;
  }

  &--on &__knob {
    transform: translateX(40rpx);
  }
}

.empty {
  padding: 72rpx 32rpx;
  text-align: center;
  background-color: #ffffff;
  border-radius: 32rpx;
  box-shadow: 0 8rpx 24rpx rgba(76, 60, 34, 0.08);

  &__title {
    display: block;
    font-size: 30rpx;
    font-weight: 600;
    color: #2f2a24;
  }

  &__desc {
    display: block;
    margin-top: 12rpx;
    font-size: 24rpx;
    color: #8c8275;
  }

  &__btn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    height: 76rpx;
    margin-top: 28rpx;
    padding: 0 36rpx;
    font-size: 26rpx;
    font-weight: 600;
    color: #ffffff;
    background-color: #3bb273;
    border-radius: 999rpx;
  }
}

.mask {
  position: fixed;
  top: 0;
  right: 0;
  bottom: 0;
  left: 0;
  z-index: 40;
  background-color: rgba(47, 42, 36, 0.35);
  animation: mask-in 0.2s ease;
}

.sheet {
  position: fixed;
  right: 0;
  bottom: 0;
  left: 0;
  z-index: 41;
  padding: 20rpx 32rpx calc(env(safe-area-inset-bottom) + 32rpx);
  background-color: #fff9f0;
  border-radius: 32rpx 32rpx 0 0;
  box-shadow: 0 -8rpx 30rpx rgba(76, 60, 34, 0.12);
  animation: sheet-up 0.24s ease;

  &__bar {
    width: 64rpx;
    height: 8rpx;
    margin: 0 auto 24rpx;
    background-color: #eaddcf;
    border-radius: 999rpx;
  }

  &__head {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  &__title {
    font-size: 32rpx;
    font-weight: 600;
    color: #2f2a24;
  }

  &__count {
    font-size: 24rpx;
    color: #8c8275;
  }

  &__desc {
    display: block;
    margin-top: 10rpx;
    font-size: 24rpx;
    color: #8c8275;
  }
}

.templates {
  display: flex;
  flex-wrap: wrap;
  gap: 16rpx;
  margin-top: 24rpx;
}

.template {
  padding: 18rpx 26rpx;
  font-size: 26rpx;
  color: #2f2a24;
  background-color: #ffffff;
  border: 2rpx solid #f1e7d9;
  border-radius: 999rpx;

  &--used {
    opacity: 0.45;
  }
}

.custom {
  display: flex;
  gap: 16rpx;
  margin-top: 28rpx;

  &__input {
    flex: 1;
    height: 88rpx;
    padding: 0 24rpx;
    box-sizing: border-box;
    font-size: 28rpx;
    color: #2f2a24;
    background-color: #ffffff;
    border: 2rpx solid #f1e7d9;
    border-radius: 24rpx;
  }

  &__placeholder {
    color: #b0a595;
  }

  &__btn {
    display: flex;
    flex: none;
    align-items: center;
    justify-content: center;
    width: 150rpx;
    height: 88rpx;
    font-size: 28rpx;
    font-weight: 600;
    color: #ffffff;
    background-color: #3bb273;
    border-radius: 24rpx;
  }
}

@keyframes sheet-up {
  from {
    transform: translateY(100%);
  }

  to {
    transform: translateY(0);
  }
}

@keyframes mask-in {
  from {
    opacity: 0;
  }

  to {
    opacity: 1;
  }
}
</style>
