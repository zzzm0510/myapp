<template>
  <view class="archive">
    <view class="current">
      <view class="current__head">
        <text class="current__month">{{ monthLabel }}</text>
        <text class="current__tag">进行中</text>
      </view>

      <view class="current__pet">
        <image class="current__pet-img" :src="petImage" mode="aspectFit" />
      </view>

      <text class="current__name">{{ petName }}</text>
      <text class="current__meta">
        {{ currentStage.name }} · 本月陪伴 {{ activeDays }} 天
      </text>

      <view class="stats">
        <view class="stats__item">
          <text class="stats__value">{{ stats.checkins }}</text>
          <text class="stats__label">打卡次数</text>
        </view>
        <view class="stats__line" />
        <view class="stats__item">
          <text class="stats__value">{{ activeDays }}</text>
          <text class="stats__label">活跃天数</text>
        </view>
        <view class="stats__line" />
        <view class="stats__item">
          <text class="stats__value">{{ stats.longestStreak }}</text>
          <text class="stats__label">最长连续</text>
        </view>
      </view>
    </view>

    <view class="section">
      <view class="section__head">
        <text class="section__title">历史月份</text>
        <text v-if="history.length" class="section__count">{{ history.length }} 个月</text>
      </view>

      <view v-if="history.length" class="history">
        <view
          v-for="item in history"
          :key="item.month"
          class="month-card"
          hover-class="month-card--active"
          :hover-stay-time="80"
          @tap="openDetail(item.month)"
        >
          <view class="month-card__thumb">
            <image class="month-card__thumb-img" :src="historyImage(item)" mode="aspectFit" />
          </view>
          <view class="month-card__info">
            <text class="month-card__month">{{ item.month }}</text>
            <text class="month-card__meta">
              {{ historyStage(item) }} · 打卡 {{ item.checkins }} 次 · 最长连续
              {{ item.longestStreak }} 天
            </text>
          </view>
          <text class="month-card__tag">已毕业</text>
          <text class="month-card__arrow">›</text>
        </view>
      </view>

      <view v-else class="empty">
        <image class="empty__pet" src="/static/pets/pet_face_curious.svg" mode="aspectFit" />
        <text class="empty__title">这个月还没有毕业记录</text>
        <text class="empty__desc">
          坚持打卡到月底，下个月这里会出现小芽龙的毕业照。
        </text>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { onLoad, onShow } from '@dcloudio/uni-app'

import type { PetColor } from '@/types/api'
import { formatDate } from '@/utils/common'
import { getOnboardingProfile } from '@/utils/onboarding'
import { getPetStage } from '@/utils/pet'
import {
  getActiveDays,
  getGrowthPoints,
  getMonthHistory,
  getMonthStats,
  type MonthStats
} from '@/utils/records'

const profile = getOnboardingProfile()
const stats = ref<MonthStats>(getMonthStats())
const growth = ref(getGrowthPoints())
const history = ref<MonthStats[]>([])
const monthLabel = formatDate(new Date(), 'YYYY-MM')

const currentStage = computed(() => getPetStage(growth.value))
const activeDays = computed(() => getActiveDays(stats.value))
const petName = computed(() => stats.value.petName || profile?.petName || '小芽龙')
const petColor = computed<PetColor>(
  () => stats.value.petColor || profile?.petColor || 'green'
)
const petImage = computed(
  () => `/static/pets/pet_stage${currentStage.value.stage}_${petColor.value}.svg`
)

function historyImage(item: MonthStats): string {
  const stage = getPetStage(item.growthPoints)
  return `/static/pets/pet_stage${stage.stage}_${item.petColor}.svg`
}

function historyStage(item: MonthStats): string {
  return getPetStage(item.growthPoints).name
}

function openDetail(month: string) {
  uni.navigateTo({ url: `/pages/archive/detail?month=${month}` })
}

onLoad(() => {
  if (!profile) {
    uni.reLaunch({ url: '/pages/onboarding/index' })
  }
})

onShow(() => {
  stats.value = getMonthStats()
  growth.value = getGrowthPoints()
  history.value = getMonthHistory()
})
</script>

<style lang="scss">
.archive {
  min-height: 100vh;
  padding: 24rpx 32rpx 60rpx;
  box-sizing: border-box;
  background-color: #fff9f0;
}

.current {
  padding: 28rpx 32rpx 32rpx;
  background-color: #ffffff;
  border-radius: 32rpx;
  box-shadow: 0 8rpx 24rpx rgba(76, 60, 34, 0.08);

  &__head {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  &__month {
    font-size: 26rpx;
    font-weight: 600;
    color: #8c8275;
  }

  &__tag {
    padding: 8rpx 20rpx;
    font-size: 22rpx;
    font-weight: 600;
    color: #2e9b60;
    background-color: #eaf9f0;
    border-radius: 999rpx;
  }

  &__pet {
    display: flex;
    align-items: center;
    justify-content: center;
    height: 260rpx;
    margin-top: 8rpx;
  }

  &__pet-img {
    width: 240rpx;
    height: 240rpx;
  }

  &__name {
    display: block;
    font-size: 36rpx;
    font-weight: 600;
    color: #2f2a24;
    text-align: center;
  }

  &__meta {
    display: block;
    margin-top: 8rpx;
    font-size: 24rpx;
    color: #8c8275;
    text-align: center;
  }
}

.stats {
  display: flex;
  align-items: center;
  margin-top: 28rpx;
  padding-top: 24rpx;
  border-top: 2rpx solid #f1e7d9;

  &__item {
    display: flex;
    flex: 1;
    flex-direction: column;
    align-items: center;
  }

  &__value {
    font-size: 40rpx;
    font-weight: 600;
    color: #2f2a24;
  }

  &__label {
    margin-top: 6rpx;
    font-size: 22rpx;
    color: #8c8275;
  }

  &__line {
    width: 2rpx;
    height: 48rpx;
    background-color: #f1e7d9;
  }
}

.section {
  margin-top: 40rpx;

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

.history {
  display: flex;
  flex-direction: column;
  gap: 20rpx;
}

.month-card {
  display: flex;
  align-items: center;
  padding: 20rpx;
  background-color: #ffffff;
  border-radius: 28rpx;
  box-shadow: 0 6rpx 18rpx rgba(76, 60, 34, 0.06);

  &__thumb {
    display: flex;
    flex: none;
    align-items: center;
    justify-content: center;
    width: 112rpx;
    height: 112rpx;
    background-color: #f3fbf6;
    border-radius: 24rpx;
  }

  &__thumb-img {
    width: 96rpx;
    height: 96rpx;
  }

  &__info {
    flex: 1;
    min-width: 0;
    margin-left: 20rpx;
  }

  &__month {
    display: block;
    font-size: 28rpx;
    font-weight: 600;
    color: #2f2a24;
  }

  &__meta {
    display: block;
    margin-top: 8rpx;
    font-size: 22rpx;
    line-height: 1.5;
    color: #8c8275;
  }

  &__tag {
    flex: none;
    padding: 8rpx 16rpx;
    margin-left: 12rpx;
    font-size: 22rpx;
    color: #2e9b60;
    background-color: #eaf9f0;
    border-radius: 999rpx;
  }

  &__arrow {
    flex: none;
    margin-left: 6rpx;
    font-size: 32rpx;
    color: #c9bfae;
  }

  &--active {
    background-color: #fdf8f0;
  }
}

.empty {
  padding: 56rpx 32rpx;
  text-align: center;
  background-color: #ffffff;
  border-radius: 32rpx;
  box-shadow: 0 8rpx 24rpx rgba(76, 60, 34, 0.08);

  &__pet {
    width: 160rpx;
    height: 160rpx;
  }

  &__title {
    display: block;
    margin-top: 12rpx;
    font-size: 28rpx;
    font-weight: 600;
    color: #2f2a24;
  }

  &__desc {
    display: block;
    margin-top: 10rpx;
    font-size: 24rpx;
    line-height: 1.6;
    color: #8c8275;
  }
}
</style>
