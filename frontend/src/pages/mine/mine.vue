<template>
  <view class="mine">
    <view class="profile">
      <view class="profile__avatar">
        <image
          v-if="avatarUrl"
          class="profile__avatar-img"
          :src="avatarUrl"
          mode="aspectFill"
        />
        <text v-else class="profile__avatar-text">{{ avatarText }}</text>
      </view>

      <view class="profile__info">
        <text class="profile__name">{{ displayName }}</text>
        <text class="profile__family">{{ familyName }} · {{ petName }}</text>
      </view>

      <view class="profile__pet">
        <image class="profile__pet-img" :src="petImage" mode="aspectFit" />
      </view>
    </view>

    <view class="menu">
      <view
        v-for="item in menuItems"
        :key="item.key"
        class="menu__item"
        hover-class="menu__item--active"
        @tap="handleMenu(item.key)"
      >
        <view
          class="menu__icon"
          :style="{ backgroundColor: toneBackground(item.tone) }"
        >
          <text class="menu__icon-text" :style="{ color: toneColor(item.tone) }">
            {{ item.icon }}
          </text>
        </view>
        <text class="menu__label">{{ item.label }}</text>
        <text class="menu__arrow">›</text>
      </view>
    </view>

    <view v-if="isLoggedIn" class="actions">
      <view class="actions__item" hover-class="actions__item--active" @tap="handleLogout">
        <text class="actions__text">退出登录</text>
      </view>
      <view
        class="actions__item"
        hover-class="actions__item--active"
        @tap="handleDeleteAccount"
      >
        <text class="actions__text actions__text--danger">注销账号</text>
      </view>
    </view>
    <view v-else class="actions">
      <view class="actions__item" hover-class="actions__item--active" @tap="goLogin">
        <text class="actions__text actions__text--primary">微信登录</text>
      </view>
    </view>

    <text class="version">小芽龙 v{{ version }}</text>
  </view>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { storeToRefs } from 'pinia'

import { deleteAccount, logoutAccount } from '@/api/account'
import { useFamilyStore } from '@/store/family'
import { useUserStore } from '@/store/user'
import { showToast } from '@/utils/common'
import { clearOnboardingProfile } from '@/utils/onboarding'
import { getPetStage } from '@/utils/pet'

interface MenuItem {
  key: string
  label: string
  icon: string
  tone: string
}

const INVITE_KEY = 'myapp_invite_code'
const version = '1.0.0'

const TONE_BACKGROUNDS: Record<string, string> = {
  green: '#EAF9F0',
  orange: '#FFE3C7',
  blue: '#DCEEFF',
  yellow: '#FFF0C2'
}

const TONE_COLORS: Record<string, string> = {
  green: '#2E9B60',
  orange: '#B0713A',
  blue: '#3A6EA5',
  yellow: '#8A6D1F'
}

const menuItems: MenuItem[] = [
  { key: 'family', label: '家庭管理', icon: '家', tone: 'green' },
  { key: 'reminder', label: '提醒设置', icon: '铃', tone: 'orange' },
  { key: 'privacy', label: '隐私政策', icon: '隐', tone: 'blue' },
  { key: 'agreement', label: '用户协议', icon: '约', tone: 'yellow' },
  { key: 'about', label: '关于', icon: '关', tone: 'green' }
]

const userStore = useUserStore()
const familyStore = useFamilyStore()
const { user, isLoggedIn } = storeToRefs(userStore)
const deleting = ref(false)

const displayName = computed(() => user.value?.nickname || '微信用户')
const avatarUrl = computed(() => user.value?.avatar_url || '')
const avatarText = computed(() =>
  user.value?.nickname ? user.value.nickname.slice(0, 1) : '我'
)
const familyName = computed(() => familyStore.family?.name || '我的家庭')
const petName = computed(() => familyStore.family?.pet?.name || '小芽龙')
const petImage = computed(() => {
  const pet = familyStore.family?.pet
  const stage = getPetStage(pet?.growth_points ?? 0)
  const color = pet?.color || 'green'
  return `/static/pets/pet_stage${stage.stage}_${color}.svg`
})

function toneBackground(tone: string): string {
  return TONE_BACKGROUNDS[tone] || '#EFE7DA'
}

function toneColor(tone: string): string {
  return TONE_COLORS[tone] || '#8C8275'
}

function handleMenu(key: string) {
  if (key === 'family') {
    uni.navigateTo({ url: '/pages/family/index' })
    return
  }
  if (key === 'reminder') {
    uni.showModal({
      title: '提醒设置',
      content: '提醒功能将在订阅消息配置完成后开放，默认提醒时间为 18:00。',
      showCancel: false
    })
    return
  }
  if (key === 'privacy') {
    uni.showModal({
      title: '隐私政策',
      content:
        '我们仅通过微信身份完成登录，不收集手机号；打卡与成长数据仅用于展示家庭成长记录。',
      showCancel: false
    })
    return
  }
  if (key === 'agreement') {
    uni.showModal({
      title: '用户协议',
      content:
        '使用小芽龙即表示你同意遵守相关法律法规，并理解本工具不提供医疗或教育建议。',
      showCancel: false
    })
    return
  }
  if (key === 'about') {
    uni.showModal({
      title: '关于小芽龙',
      content: `小芽龙 v${version}，陪孩子一起养成好习惯。`,
      showCancel: false
    })
  }
}

function clearLocalAccount() {
  userStore.logout()
  familyStore.clear()
  clearOnboardingProfile()
  uni.removeStorageSync(INVITE_KEY)
}

function handleLogout() {
  uni.showModal({
    title: '退出登录',
    content: '退出后本地账号数据将被清除，确定退出吗？',
    confirmColor: '#E5533D',
    success: async (res) => {
      if (!res.confirm) {
        return
      }
      try {
        await logoutAccount()
      } catch (error) {
        console.error('退出登录失败', error)
      }
      clearLocalAccount()
      showToast('已退出登录')
      setTimeout(() => {
        uni.reLaunch({ url: '/pages/login/login' })
      }, 500)
    }
  })
}

function handleDeleteAccount() {
  if (deleting.value) {
    return
  }
  uni.showModal({
    title: '注销账号',
    content: '注销后本地账号数据将被删除，且无法恢复。确定继续吗？',
    confirmColor: '#E5533D',
    success: (first) => {
      if (!first.confirm) {
        return
      }
      uni.showModal({
        title: '再次确认',
        content: '这是最后一次确认，注销后所有成长记录都会消失。',
        confirmText: '确认注销',
        confirmColor: '#E5533D',
        success: async (second) => {
          if (!second.confirm) {
            return
          }
          deleting.value = true
          try {
            await deleteAccount()
            clearLocalAccount()
            showToast('账号已注销')
            setTimeout(() => {
              uni.reLaunch({ url: '/pages/login/login' })
            }, 600)
          } catch (error) {
            console.error('注销账号失败', error)
          } finally {
            deleting.value = false
          }
        }
      })
    }
  })
}

function goLogin() {
  uni.reLaunch({ url: '/pages/login/login' })
}

async function refreshAccount() {
  if (!isLoggedIn.value) {
    return
  }
  try {
    if (!user.value) {
      await userStore.fetchMe()
    }
    await familyStore.load(true, true)
  } catch (error) {
    console.error('加载账号信息失败', error)
  }
}

onShow(() => {
  refreshAccount()
})
</script>

<style lang="scss">
.mine {
  min-height: 100vh;
  padding: 24rpx 32rpx 60rpx;
  box-sizing: border-box;
  background-color: #fff9f0;
}

.profile {
  display: flex;
  align-items: center;
  padding: 32rpx;
  background-color: #ffffff;
  border-radius: 32rpx;
  box-shadow: 0 8rpx 24rpx rgba(76, 60, 34, 0.08);

  &__avatar {
    display: flex;
    flex: none;
    align-items: center;
    justify-content: center;
    width: 112rpx;
    height: 112rpx;
    overflow: hidden;
    background-color: #eaf9f0;
    border-radius: 50%;
  }

  &__avatar-img {
    width: 100%;
    height: 100%;
  }

  &__avatar-text {
    font-size: 40rpx;
    font-weight: 600;
    color: #2e9b60;
  }

  &__info {
    flex: 1;
    min-width: 0;
    margin-left: 24rpx;
  }

  &__name {
    display: block;
    font-size: 36rpx;
    font-weight: 600;
    color: #2f2a24;
  }

  &__family {
    display: block;
    margin-top: 8rpx;
    overflow: hidden;
    font-size: 24rpx;
    color: #8c8275;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  &__pet {
    display: flex;
    flex: none;
    align-items: center;
    justify-content: center;
    width: 96rpx;
    height: 96rpx;
    margin-left: 16rpx;
    background-color: #f3fbf6;
    border-radius: 28rpx;
  }

  &__pet-img {
    width: 80rpx;
    height: 80rpx;
  }
}

.menu {
  margin-top: 24rpx;
  padding: 0 32rpx;
  background-color: #ffffff;
  border-radius: 32rpx;
  box-shadow: 0 8rpx 24rpx rgba(76, 60, 34, 0.08);

  &__item {
    display: flex;
    align-items: center;
    padding: 26rpx 0;
    border-bottom: 2rpx solid #f7f0e5;
    border-radius: 12rpx;
  }

  &__item:last-child {
    border-bottom: none;
  }

  &__item--active {
    background-color: #fdf8f0;
  }

  &__icon {
    display: flex;
    flex: none;
    align-items: center;
    justify-content: center;
    width: 64rpx;
    height: 64rpx;
    border-radius: 18rpx;
  }

  &__icon-text {
    font-size: 26rpx;
    font-weight: 600;
  }

  &__label {
    flex: 1;
    margin-left: 20rpx;
    font-size: 28rpx;
    color: #2f2a24;
  }

  &__arrow {
    flex: none;
    font-size: 32rpx;
    color: #c9bfae;
  }
}

.actions {
  margin-top: 24rpx;
  background-color: #ffffff;
  border-radius: 32rpx;
  box-shadow: 0 8rpx 24rpx rgba(76, 60, 34, 0.08);

  &__item {
    display: flex;
    align-items: center;
    justify-content: center;
    height: 96rpx;
    border-bottom: 2rpx solid #f7f0e5;
  }

  &__item:last-child {
    border-bottom: none;
  }

  &__item--active {
    background-color: #fdf8f0;
  }

  &__text {
    font-size: 28rpx;
    color: #2f2a24;
  }

  &__text--danger {
    color: #e5533d;
  }

  &__text--primary {
    font-weight: 600;
    color: #2e9b60;
  }
}

.version {
  display: block;
  margin-top: 32rpx;
  font-size: 22rpx;
  color: #b0a595;
  text-align: center;
}
</style>
