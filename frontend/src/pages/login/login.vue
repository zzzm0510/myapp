<template>
  <view class="login">
    <view class="login__brand">
      <view class="brand-badge">芽</view>
      <text class="login__title">小习惯，大成长</text>
      <text class="login__subtitle">每天喂一喂，小芽龙就长大一点</text>
    </view>

    <view class="login__pet">
      <image class="login__pet-img" src="/static/pets/pet_stage2_green.svg" mode="aspectFit" />
    </view>

    <view class="login__panel">
      <view class="agree" @tap="toggleAgree">
        <view :class="['agree__box', { 'agree__box--on': agreed }]">
          <text v-if="agreed" class="agree__tick">✓</text>
        </view>
        <text class="agree__text">
          我已阅读并同意
          <text class="agree__link" @tap.stop="openDoc('用户协议')">《用户协议》</text>
          <text class="agree__link" @tap.stop="openDoc('隐私政策')">《隐私政策》</text>
          和
          <text class="agree__link" @tap.stop="openDoc('儿童个人信息保护规则')"
            >《儿童个人信息保护规则》</text
          >
        </text>
      </view>

      <view
        :class="['login__btn', { 'login__btn--loading': loading }]"
        hover-class="login__btn--active"
        :hover-stay-time="80"
        @tap="handleLogin"
      >
        <text>{{ loading ? '登录中…' : '微信一键登录' }}</text>
      </view>

      <text class="login__tip">仅使用微信身份登录，不获取手机号</text>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { storeToRefs } from 'pinia'

import { useFamilyStore } from '@/store/family'
import { useUserStore } from '@/store/user'
import { showToast } from '@/utils/common'
import { clearOnboardingProfile } from '@/utils/onboarding'

const userStore = useUserStore()
const familyStore = useFamilyStore()
const { isLoggedIn } = storeToRefs(userStore)

const agreed = ref(false)
const loading = ref(false)
const inviteCode = ref('')

onLoad((options) => {
  const raw = options?.invite
  if (typeof raw === 'string') {
    inviteCode.value = raw.trim().toUpperCase().slice(0, 6)
  }
})

function toggleAgree() {
  agreed.value = !agreed.value
}

function openDoc(name: string) {
  uni.showModal({
    title: name,
    content: `${name}将在正式版提供，请留意后续更新。`,
    showCancel: false,
    confirmText: '知道了'
  })
}

function getErrorMessage(error: unknown): string {
  if (error instanceof Error) {
    return error.message
  }
  if (typeof error === 'object' && error !== null && 'errMsg' in error) {
    return String((error as { errMsg: unknown }).errMsg)
  }
  return '登录失败，请稍后重试'
}

function enterApp(needOnboarding: boolean) {
  if (needOnboarding) {
    const suffix = inviteCode.value ? `?invite=${inviteCode.value}` : ''
    uni.reLaunch({ url: `/pages/onboarding/index${suffix}` })
    return
  }
  uni.switchTab({ url: '/pages/index/index' })
}

async function handleLogin() {
  if (loading.value) {
    return
  }

  if (isLoggedIn.value) {
    loading.value = true
    try {
      const family = await familyStore.load(true)
      enterApp(!family)
    } catch (error) {
      console.error('获取家庭信息失败', error)
      showToast(getErrorMessage(error))
    } finally {
      loading.value = false
    }
    return
  }

  if (!agreed.value) {
    showToast('请先阅读并同意协议')
    return
  }

  loading.value = true
  try {
    const result = await userStore.login()
    familyStore.clear()
    if (result.need_onboarding) {
      clearOnboardingProfile()
    }
    showToast('登录成功', 'success')
    setTimeout(() => enterApp(result.need_onboarding), 600)
  } catch (error) {
    console.error('微信登录失败', error)
    showToast(getErrorMessage(error))
  } finally {
    loading.value = false
  }
}
</script>

<style lang="scss">
.login {
  display: flex;
  flex-direction: column;
  align-items: center;
  min-height: 100vh;
  padding: 150rpx 48rpx calc(env(safe-area-inset-bottom) + 56rpx);
  box-sizing: border-box;
  background-color: #fff9f0;

  &__brand {
    display: flex;
    flex-direction: column;
    align-items: center;
  }

  &__title {
    margin-top: 32rpx;
    font-size: 48rpx;
    font-weight: 600;
    color: #2f2a24;
    letter-spacing: 1rpx;
  }

  &__subtitle {
    margin-top: 16rpx;
    font-size: 26rpx;
    color: #8c8275;
  }

  &__pet {
    display: flex;
    flex: 1;
    align-items: center;
    justify-content: center;
    width: 100%;
    min-height: 420rpx;
  }

  &__pet-img {
    width: 420rpx;
    height: 420rpx;
  }

  &__panel {
    width: 100%;
    padding: 36rpx 32rpx 32rpx;
    box-sizing: border-box;
    background-color: #ffffff;
    border-radius: 32rpx;
    box-shadow: 0 8rpx 24rpx rgba(76, 60, 34, 0.08);
  }

  &__btn {
    display: flex;
    align-items: center;
    justify-content: center;
    height: 96rpx;
    margin-top: 32rpx;
    font-size: 32rpx;
    font-weight: 600;
    color: #ffffff;
    background-color: #3bb273;
    border-radius: 24rpx;

    &--active {
      background-color: #2e9b60;
    }

    &--loading {
      opacity: 0.7;
    }
  }

  &__tip {
    display: block;
    margin-top: 24rpx;
    font-size: 22rpx;
    color: #b0a595;
    text-align: center;
  }
}

.brand-badge {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 96rpx;
  height: 96rpx;
  font-size: 44rpx;
  font-weight: 700;
  color: #2e9b60;
  background-color: #eaf9f0;
  border-radius: 28rpx;
}

.agree {
  display: flex;
  align-items: flex-start;

  &__box {
    display: flex;
    flex: none;
    align-items: center;
    justify-content: center;
    width: 32rpx;
    height: 32rpx;
    margin-top: 2rpx;
    box-sizing: border-box;
    border: 2rpx solid #d8cbb8;
    border-radius: 10rpx;

    &--on {
      background-color: #3bb273;
      border-color: #3bb273;
    }
  }

  &__tick {
    font-size: 22rpx;
    line-height: 1;
    color: #ffffff;
  }

  &__text {
    margin-left: 14rpx;
    font-size: 22rpx;
    line-height: 1.7;
    color: #8c8275;
  }

  &__link {
    color: #2e9b60;
  }
}
</style>
