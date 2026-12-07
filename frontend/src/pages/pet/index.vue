<template>
  <view class="pet">
    <view v-if="loading && !loadedOnce" class="pet-state">
      <text class="pet-state__text">正在加载宠物信息…</text>
    </view>
    <view v-else-if="loadError && !loadedOnce" class="pet-state">
      <text class="pet-state__text">{{ loadError }}</text>
      <text class="pet-state__retry" @tap="loadPet(true)">重新加载</text>
    </view>

    <template v-else>
      <view class="hero">
        <view class="hero__top">
          <text class="hero__eyebrow">我的小芽龙</text>
          <text class="hero__stage">{{ stage.name }}</text>
        </view>

        <view
          :class="['hero__pet-wrap', { 'hero__pet-wrap--cheer': cheering }]"
          @tap="cheerPet"
        >
          <image class="hero__pet" :src="petImage" mode="aspectFit" />
        </view>

        <view class="hero__name-row">
          <text class="hero__name">{{ petName }}</text>
          <view class="hero__rename" @tap="renamePet">改名</view>
        </view>
        <text class="hero__meta">成长值 {{ points }} · {{ stage.name }}</text>
      </view>

      <view class="card">
        <view class="card__head">
          <text class="card__title">成长进度</text>
          <text class="card__value">{{ points }}</text>
        </view>
        <text class="card__hint">
          {{ stage.next ? `距离下一阶段还需 ${remaining} 点` : '已经是最高阶段啦' }}
        </text>
        <view class="progress">
          <view class="progress__fill" :style="{ width: `${progress}%` }" />
        </view>
        <view class="progress__axis">
          <text class="progress__axis-text">{{ stage.min }}</text>
          <text class="progress__axis-text">{{ stage.next ?? '满级' }}</text>
        </view>
      </view>

      <view class="card">
        <text class="card__title">成长阶段</text>
        <view class="stages">
          <view
            v-for="item in stageList"
            :key="item.stage"
            :class="['stage', 'stage--' + item.state]"
          >
            <image class="stage__img" :src="item.image" mode="aspectFit" />
            <text class="stage__name">{{ item.name }}</text>
            <text class="stage__min">{{ item.min }} 点</text>
          </view>
        </view>
      </view>

      <view class="card">
        <text class="card__title">关于{{ petName }}</text>
        <text class="about">
          它不会饿肚子，也不会离开你。你每完成一次打卡，它就会长大一点点。
        </text>
      </view>

      <view class="footer" hover-class="footer--active" @tap="goHome">回首页喂它</view>
    </template>
  </view>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'

import { updatePet } from '@/api/family'
import { useFamilyStore } from '@/store/family'
import type { PetColor } from '@/types/api'
import { showToast } from '@/utils/common'
import { getPetStage, PET_STAGES } from '@/utils/pet'
import { ApiRequestError } from '@/utils/request'

const familyStore = useFamilyStore()

const loading = ref(false)
const loadedOnce = ref(false)
const loadError = ref('')
const cheering = ref(false)
const renaming = ref(false)

let cheerTimer: ReturnType<typeof setTimeout> | null = null

const pet = computed(() => familyStore.family?.pet ?? null)
const petName = computed(() => pet.value?.name || '小芽龙')
const points = computed(() => pet.value?.growth_points ?? 0)
const petColor = computed<PetColor>(() => (pet.value?.color as PetColor) || 'green')
const stage = computed(() => getPetStage(points.value))
const petImage = computed(
  () => `/static/pets/pet_stage${stage.value.stage}_${petColor.value}.svg`
)

const progress = computed(() => {
  const meta = stage.value
  if (!meta.next) {
    return 100
  }
  const span = meta.next - meta.min
  const value = ((points.value - meta.min) / span) * 100
  return Math.min(100, Math.max(0, Math.round(value)))
})

const remaining = computed(() => {
  const next = stage.value.next
  return next ? Math.max(0, next - points.value) : 0
})

const stageList = computed(() =>
  PET_STAGES.map((item) => {
    let state = 'locked'
    if (item.stage === stage.value.stage) {
      state = 'current'
    } else if (points.value >= item.min) {
      state = 'done'
    }
    return {
      ...item,
      state,
      image: `/static/pets/pet_stage${item.stage}_${petColor.value}.svg`
    }
  })
)

async function loadPet(force = false) {
  if (loading.value) {
    return
  }
  loading.value = true
  loadError.value = ''
  try {
    const family = await familyStore.load(force, true)
    if (!family) {
      uni.reLaunch({ url: '/pages/onboarding/index' })
      return
    }
    loadedOnce.value = true
  } catch (error) {
    if (error instanceof ApiRequestError && error.code === 1002) {
      uni.reLaunch({ url: '/pages/onboarding/index' })
      return
    }
    loadError.value = '宠物信息加载失败，请稍后重试'
    console.error('加载宠物信息失败', error)
  } finally {
    loading.value = false
  }
}

function cheerPet() {
  if (cheering.value) {
    return
  }
  cheering.value = true
  showToast('小芽龙蹭了蹭你')
  if (cheerTimer) {
    clearTimeout(cheerTimer)
  }
  cheerTimer = setTimeout(() => {
    cheering.value = false
  }, 650)
}

function renamePet() {
  if (renaming.value) {
    return
  }
  uni.showModal({
    title: '给宠物改名',
    editable: true,
    content: petName.value,
    placeholderText: '请输入 1–8 个字',
    success: async (res) => {
      if (!res.confirm) {
        return
      }
      const content = (res as { content?: string }).content
      const name = (content || '').trim()
      if (!name) {
        showToast('请输入名字')
        return
      }
      if (name.length > 8) {
        showToast('名字最多 8 个字')
        return
      }
      if (name === petName.value) {
        return
      }

      renaming.value = true
      try {
        const updated = await updatePet({ name })
        const family = familyStore.family
        if (family) {
          familyStore.setFamily({ ...family, pet: updated })
        }
        showToast('已改名')
      } catch (error) {
        console.error('改名失败', error)
      } finally {
        renaming.value = false
      }
    }
  })
}

function goHome() {
  uni.switchTab({ url: '/pages/index/index' })
}

onShow(() => {
  loadPet(true)
})

onBeforeUnmount(() => {
  if (cheerTimer) {
    clearTimeout(cheerTimer)
  }
})
</script>

<style lang="scss">
.pet {
  min-height: 100vh;
  padding: 24rpx 32rpx 60rpx;
  box-sizing: border-box;
  background-color: #fff9f0;
}

.pet-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 160rpx 40rpx;
  text-align: center;

  &__text {
    font-size: 26rpx;
    color: #8c8275;
  }

  &__retry {
    margin-top: 24rpx;
    font-size: 26rpx;
    font-weight: 600;
    color: #2e9b60;
  }
}

.hero {
  padding: 28rpx 32rpx 32rpx;
  background-color: #ffffff;
  border-radius: 32rpx;
  box-shadow: 0 8rpx 24rpx rgba(76, 60, 34, 0.08);

  &__top {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  &__eyebrow {
    font-size: 24rpx;
    color: #8c8275;
  }

  &__stage {
    padding: 8rpx 20rpx;
    font-size: 22rpx;
    font-weight: 600;
    color: #2e9b60;
    background-color: #eaf9f0;
    border-radius: 999rpx;
  }

  &__pet-wrap {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 360rpx;
    height: 360rpx;
    margin: 24rpx auto 0;
    background-color: #f3fbf6;
    border-radius: 50%;
  }

  &__pet-wrap--cheer {
    animation: pet-dance 0.65s ease;
  }

  &__pet {
    width: 320rpx;
    height: 320rpx;
  }

  &__name-row {
    display: flex;
    align-items: center;
    justify-content: center;
    margin-top: 20rpx;
  }

  &__name {
    font-size: 40rpx;
    font-weight: 600;
    color: #2f2a24;
  }

  &__rename {
    margin-left: 16rpx;
    padding: 8rpx 20rpx;
    font-size: 22rpx;
    font-weight: 600;
    color: #2e9b60;
    border: 2rpx solid #3bb273;
    border-radius: 999rpx;
  }

  &__meta {
    display: block;
    margin-top: 10rpx;
    font-size: 24rpx;
    color: #8c8275;
    text-align: center;
  }
}

.card {
  margin-top: 24rpx;
  padding: 32rpx;
  background-color: #ffffff;
  border-radius: 32rpx;
  box-shadow: 0 8rpx 24rpx rgba(76, 60, 34, 0.08);

  &__head {
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
  }

  &__title {
    display: block;
    font-size: 30rpx;
    font-weight: 600;
    color: #2f2a24;
  }

  &__value {
    font-size: 40rpx;
    font-weight: 600;
    color: #3bb273;
  }

  &__hint {
    display: block;
    margin-top: 8rpx;
    font-size: 24rpx;
    color: #8c8275;
  }
}

.progress {
  height: 20rpx;
  margin-top: 20rpx;
  overflow: hidden;
  background-color: #f1e7d9;
  border-radius: 999rpx;

  &__fill {
    height: 100%;
    background-color: #3bb273;
    border-radius: 999rpx;
    transition: width 0.4s ease;
  }

  &__axis {
    display: flex;
    justify-content: space-between;
    margin-top: 8rpx;
  }

  &__axis-text {
    font-size: 20rpx;
    color: #b0a595;
  }
}

.stages {
  display: flex;
  gap: 12rpx;
  margin-top: 24rpx;
}

.stage {
  display: flex;
  flex: 1;
  flex-direction: column;
  align-items: center;
  padding: 14rpx 0;
  border-radius: 20rpx;

  &__img {
    width: 92rpx;
    height: 92rpx;
  }

  &__name {
    margin-top: 6rpx;
    font-size: 24rpx;
    color: #2f2a24;
  }

  &__min {
    margin-top: 4rpx;
    font-size: 20rpx;
    color: #b0a595;
  }

  &--locked {
    opacity: 0.35;
  }

  &--current {
    background-color: #eaf9f0;
  }

  &--current .stage__name {
    font-weight: 600;
    color: #2e9b60;
  }
}

.about {
  display: block;
  margin-top: 14rpx;
  font-size: 24rpx;
  line-height: 1.8;
  color: #8c8275;
}

.footer {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 96rpx;
  margin-top: 32rpx;
  font-size: 30rpx;
  font-weight: 600;
  color: #ffffff;
  background-color: #3bb273;
  border-radius: 24rpx;

  &--active {
    background-color: #2e9b60;
  }
}

@keyframes pet-dance {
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
