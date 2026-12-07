<template>
  <view class="page">
    <view class="profile">
      <view class="avatar">
        <text v-if="avatarText">{{ avatarText }}</text>
        <text v-else class="avatar__placeholder">未登录</text>
      </view>

      <view class="profile__info">
        <text class="profile__name">{{ displayName }}</text>
        <text class="profile__desc">{{ isLoggedIn ? `用户 ID：${user?.id}` : '登录后可同步用户信息' }}</text>
      </view>
    </view>

    <view v-if="isLoggedIn" class="card">
      <wd-cell-group border>
        <wd-cell title="昵称" :value="user?.nickname || '未设置'" />
        <wd-cell title="OpenID" :value="maskedOpenid" />
        <wd-cell title="注册时间" :value="registeredAt" />
      </wd-cell-group>

      <wd-button
        block
        custom-class="btn-spacing"
        :loading="refreshing"
        @click="refreshUser"
      >
        刷新用户信息
      </wd-button>
      <wd-button
        type="danger"
        plain
        block
        custom-class="btn-spacing"
        @click="handleLogout"
      >
        退出登录
      </wd-button>
    </view>

    <view v-else class="card">
      <text class="tips">登录后可查看用户信息，并体验需要鉴权的接口。</text>
      <wd-button type="primary" block custom-class="btn-spacing" @click="goLogin">
        微信登录
      </wd-button>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { storeToRefs } from 'pinia'

import { useUserStore } from '@/store/user'
import { formatDate } from '@/utils/common'

const userStore = useUserStore()
const { user, isLoggedIn } = storeToRefs(userStore)

const refreshing = ref(false)

const displayName = computed(() => user.value?.nickname || (isLoggedIn.value ? '微信用户' : '未登录'))
const avatarText = computed(() => (user.value?.nickname ? user.value.nickname.slice(0, 1) : ''))
const maskedOpenid = computed(() => {
  const openid = user.value?.openid || ''
  if (openid.length <= 10) {
    return openid || '--'
  }
  return `${openid.slice(0, 6)}****${openid.slice(-4)}`
})
const registeredAt = computed(() =>
  user.value?.created_at ? formatDate(user.value.created_at, 'YYYY-MM-DD') : '--'
)

async function refreshUser() {
  refreshing.value = true
  try {
    await userStore.fetchMe()
    uni.showToast({ title: '已刷新', icon: 'none' })
  } catch {
    userStore.logout()
  } finally {
    refreshing.value = false
  }
}

function handleLogout() {
  userStore.logout()
  uni.showToast({ title: '已退出登录', icon: 'none' })
}

function goLogin() {
  uni.navigateTo({ url: '/pages/login/login' })
}

onShow(() => {
  if (isLoggedIn.value && !user.value) {
    userStore.fetchMe().catch(() => userStore.logout())
  }
})
</script>

<style lang="scss">
.page {
  min-height: 100vh;
  padding: 32rpx;
  box-sizing: border-box;
}

.profile {
  display: flex;
  align-items: center;
  padding: 40rpx 8rpx;

  &__info {
    margin-left: 24rpx;
  }

  &__name {
    display: block;
    font-size: 38rpx;
    font-weight: 600;
    color: #1f2329;
  }

  &__desc {
    display: block;
    margin-top: 10rpx;
    font-size: 24rpx;
    color: #8f959e;
  }
}

.avatar {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 120rpx;
  height: 120rpx;
  font-size: 40rpx;
  color: #ffffff;
  background: linear-gradient(135deg, #1989fa, #4fc3f7);
  border-radius: 50%;

  &__placeholder {
    font-size: 22rpx;
  }
}

.card {
  padding: 32rpx;
  background-color: #ffffff;
  border-radius: 24rpx;
}

.tips {
  display: block;
  font-size: 26rpx;
  color: #8f959e;
  line-height: 1.6;
}

.btn-spacing {
  margin-top: 24rpx;
}
</style>
