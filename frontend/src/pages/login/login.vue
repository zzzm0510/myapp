<template>
  <view class="page">
    <view class="header">
      <text class="header__title">欢迎使用 myapp</text>
      <text class="header__desc">使用微信账号一键登录</text>
    </view>

    <view class="card">
      <wd-button type="primary" block :loading="loading" @click="handleLogin">
        微信一键登录
      </wd-button>

      <text class="tips">
        登录即表示同意使用微信身份完成账号绑定。开发调试时请确认后端已配置 AppID 和
        AppSecret，并在微信开发者工具中勾选「不校验合法域名」。
      </text>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { storeToRefs } from 'pinia'

import { useUserStore } from '@/store/user'

const userStore = useUserStore()
const { isLoggedIn } = storeToRefs(userStore)

const loading = ref(false)

async function handleLogin() {
  if (isLoggedIn.value) {
    uni.switchTab({ url: '/pages/mine/mine' })
    return
  }

  loading.value = true
  try {
    await userStore.login()
    uni.showToast({ title: '登录成功', icon: 'success' })
    setTimeout(() => {
      uni.switchTab({ url: '/pages/mine/mine' })
    }, 600)
  } catch (error) {
    console.error('微信登录失败', error)
    let message = '登录失败'
    if (error instanceof Error) {
      message = error.message
    } else if (typeof error === 'object' && error !== null && 'errMsg' in error) {
      message = String((error as { errMsg: unknown }).errMsg)
    }
    uni.showToast({ title: message, icon: 'none' })
  } finally {
    loading.value = false
  }
}
</script>

<style lang="scss">
.page {
  min-height: 100vh;
  padding: 80rpx 40rpx;
  box-sizing: border-box;
}

.header {
  margin-bottom: 56rpx;
  text-align: center;

  &__title {
    display: block;
    font-size: 44rpx;
    font-weight: 600;
    color: #1f2329;
  }

  &__desc {
    display: block;
    margin-top: 16rpx;
    font-size: 26rpx;
    color: #8f959e;
  }
}

.card {
  padding: 40rpx 32rpx;
  background-color: #ffffff;
  border-radius: 24rpx;
}

.tips {
  display: block;
  margin-top: 32rpx;
  font-size: 24rpx;
  color: #8f959e;
  line-height: 1.7;
}
</style>
