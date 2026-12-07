<template>
  <view class="detail">
    <view v-if="loading" class="loading">
      <text class="loading__text">正在加载成长册…</text>
    </view>
    <view v-else-if="hasData" class="detail__content">
      <view class="hero">
        <view class="hero__head">
          <text class="hero__month">{{ monthLabel }}</text>
          <text :class="['hero__tag', { 'hero__tag--current': isCurrentMonth }]">
            {{ isCurrentMonth ? '进行中' : '已毕业' }}
          </text>
        </view>

        <view class="hero__pet">
          <image class="hero__pet-img" :src="petImage" mode="aspectFit" />
        </view>

        <text class="hero__name">{{ petName }}</text>
        <text class="hero__stage">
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

      <view class="card">
        <text class="card__title">打卡日历</text>
        <view class="calendar">
          <view class="calendar__week">
            <text v-for="week in WEEK_DAYS" :key="week" class="calendar__weekday">
              {{ week }}
            </text>
          </view>
          <view class="calendar__grid">
            <view v-for="(cell, index) in calendarCells" :key="index" class="calendar__cell">
              <view
                v-if="cell.day"
                :class="[
                  'calendar__day',
                  { 'calendar__day--checked': cell.checked }
                ]"
              >
                <text class="calendar__day-text">{{ cell.day }}</text>
              </view>
            </view>
          </view>
        </view>
      </view>

      <view class="card">
        <text class="card__title">本月徽章</text>
        <view class="badges">
          <view
            v-for="badge in badges"
            :key="badge.days"
            :class="['badge', { 'badge--lit': badge.lit }]"
          >
            <view class="badge__icon">
              <text class="badge__num">{{ badge.days }}</text>
            </view>
            <text class="badge__label">连续 {{ badge.days }} 天</text>
          </view>
        </view>
      </view>

      <view class="footer">
        <button class="footer__share" open-type="share">分享给家人</button>
        <view class="footer__save" hover-class="footer__save--active" @tap="saveCard">
          {{ saving ? '生成中…' : '保存成长卡' }}
        </view>
      </view>
    </view>

    <view v-else class="empty">
      <image class="empty__pet" src="/static/pets/pet_face_curious.svg" mode="aspectFit" />
      <text class="empty__title">{{ monthLabel }}还没有记录</text>
      <text class="empty__desc">完成打卡后，这里会留下这个月的成长足迹。</text>
      <view class="empty__btn" @tap="backToArchive">返回成长册</view>
    </view>

    <canvas canvas-id="archiveCanvas" id="archiveCanvas" class="canvas" />
  </view>
</template>

<script setup lang="ts">
import { computed, getCurrentInstance, ref } from 'vue'
import { onLoad, onShareAppMessage } from '@dcloudio/uni-app'

import { getArchiveDetail } from '@/api/archive'
import type { ArchiveDetail, PetColor } from '@/types/api'
import { formatDate, showToast } from '@/utils/common'
import { ApiRequestError } from '@/utils/request'

interface CalendarCell {
  day: number
  checked: boolean
}

const WEEK_DAYS = ['一', '二', '三', '四', '五', '六', '日']
const BADGE_STEPS = [3, 7, 14, 30]

const instance = getCurrentInstance()
const month = ref(formatDate(new Date(), 'YYYY-MM'))
const detail = ref<ArchiveDetail | null>(null)
const loading = ref(false)
const saving = ref(false)

const currentMonth = formatDate(new Date(), 'YYYY-MM')
const isCurrentMonth = computed(() => month.value === currentMonth)
const hasData = computed(() => Boolean(detail.value))
const monthLabel = computed(() => {
  const [year, value] = month.value.split('-')
  return `${year}年${Number(value)}月`
})
const currentStage = computed(() => ({ name: detail.value?.stage_name ?? '幼崽' }))
const activeDays = computed(() => detail.value?.active_days ?? 0)
const stats = computed(() => ({
  checkins: detail.value?.checkins ?? 0,
  longestStreak: detail.value?.longest_streak ?? 0
}))
const petName = computed(() => detail.value?.pet_name || '小芽龙')
const petColor = computed<PetColor>(
  () => (detail.value?.pet_color as PetColor) || 'green'
)
const petImage = computed(
  () => `/static/pets/pet_stage${detail.value?.stage ?? 1}_${petColor.value}.svg`
)
const checkedDates = computed(() => new Set(detail.value?.days ?? []))
const badges = computed(() =>
  BADGE_STEPS.map((days) => ({
    days,
    lit: detail.value?.badges.includes(days) ?? false
  }))
)

const calendarCells = computed<CalendarCell[]>(() => {
  const [yearValue, monthValue] = month.value.split('-')
  const year = Number(yearValue)
  const monthNumber = Number(monthValue)
  const total = new Date(year, monthNumber, 0).getDate()
  const offset = (new Date(year, monthNumber - 1, 1).getDay() + 6) % 7
  const cells: CalendarCell[] = []

  for (let index = 0; index < offset; index += 1) {
    cells.push({ day: 0, checked: false })
  }
  for (let day = 1; day <= total; day += 1) {
    const key = `${month.value}-${String(day).padStart(2, '0')}`
    cells.push({ day, checked: checkedDates.value.has(key) })
  }
  while (cells.length < 42) {
    cells.push({ day: 0, checked: false })
  }
  return cells
})

function backToArchive() {
  uni.navigateBack({
    fail: () => {
      uni.switchTab({ url: '/pages/archive/index' })
    }
  })
}

function saveCard() {
  if (saving.value || !detail.value) {
    return
  }
  saving.value = true
  uni.showLoading({ title: '生成中...', mask: true })

  const ctx = uni.createCanvasContext('archiveCanvas', instance?.proxy)

  ctx.setFillStyle('#FFF9F0')
  ctx.fillRect(0, 0, 600, 800)

  ctx.setFillStyle('#FFFFFF')
  ctx.fillRect(40, 40, 520, 720)

  ctx.setFillStyle('#EAF9F0')
  ctx.beginPath()
  ctx.arc(300, 270, 86, 0, Math.PI * 2)
  ctx.fill()

  ctx.setFillStyle('#3BB273')
  ctx.beginPath()
  ctx.arc(274, 226, 30, 0, Math.PI * 2)
  ctx.fill()
  ctx.beginPath()
  ctx.arc(326, 226, 30, 0, Math.PI * 2)
  ctx.fill()

  ctx.setFillStyle('#2E9B60')
  ctx.fillRect(296, 226, 8, 66)

  ctx.setTextAlign('center')
  ctx.setFillStyle('#8C8275')
  ctx.setFontSize(28)
  ctx.fillText(monthLabel.value, 300, 110)

  ctx.setFillStyle(isCurrentMonth.value ? '#2E9B60' : '#B0713A')
  ctx.setFontSize(22)
  ctx.fillText(isCurrentMonth.value ? '进行中' : '已毕业', 300, 146)

  ctx.setFillStyle('#2F2A24')
  ctx.setFontSize(44)
  ctx.fillText(petName.value, 300, 410)

  ctx.setFillStyle('#8C8275')
  ctx.setFontSize(26)
  ctx.fillText(
    `${currentStage.value.name} · 本月陪伴 ${activeDays.value} 天`,
    300,
    454
  )

  ctx.setStrokeStyle('#F1E7D9')
  ctx.setLineWidth(2)
  ctx.beginPath()
  ctx.moveTo(110, 490)
  ctx.lineTo(490, 490)
  ctx.stroke()

  ctx.setFillStyle('#2F2A24')
  ctx.setFontSize(42)
  ctx.fillText(String(stats.value.checkins), 160, 560)
  ctx.fillText(String(activeDays.value), 300, 560)
  ctx.fillText(String(stats.value.longestStreak), 440, 560)

  ctx.setFillStyle('#8C8275')
  ctx.setFontSize(22)
  ctx.fillText('打卡次数', 160, 596)
  ctx.fillText('活跃天数', 300, 596)
  ctx.fillText('最长连续', 440, 596)

  ctx.setFillStyle('#B0A595')
  ctx.setFontSize(22)
  ctx.fillText('小芽龙 · 成长册', 300, 710)

  ctx.draw(false, () => {
    uni.canvasToTempFilePath(
      {
        canvasId: 'archiveCanvas',
        success: (res) => {
          uni.saveImageToPhotosAlbum({
            filePath: res.tempFilePath,
            success: () => {
              uni.hideLoading()
              showToast('已保存到相册')
            },
            fail: () => {
              uni.hideLoading()
              uni.showModal({
                title: '保存失败',
                content: '请允许保存图片到相册后重试。',
                confirmText: '去设置',
                success: (modal) => {
                  if (modal.confirm) {
                    uni.openSetting()
                  }
                }
              })
            },
            complete: () => {
              saving.value = false
            }
          })
        },
        fail: () => {
          uni.hideLoading()
          saving.value = false
          showToast('生成失败，请重试')
        }
      },
      instance?.proxy
    )
  })
}

async function loadDetail(target: string) {
  loading.value = true
  try {
    detail.value = await getArchiveDetail(target)
  } catch (error) {
    if (error instanceof ApiRequestError && error.code === 1002) {
      uni.reLaunch({ url: '/pages/onboarding/index' })
      return
    }
    if (error instanceof ApiRequestError && error.code === 2007) {
      detail.value = null
      return
    }
    detail.value = null
    console.error('加载成长册详情失败', error)
  } finally {
    loading.value = false
  }
}

onLoad((options) => {
  const value = options?.month
  if (typeof value === 'string' && /^\d{4}-\d{2}$/.test(value)) {
    month.value = value
  }
  loadDetail(month.value)
})

onShareAppMessage(() => ({
  title: `${petName.value}的${monthLabel.value}成长记录`,
  path: `/pages/archive/detail?month=${month.value}`
}))
</script>

<style lang="scss">
.detail {
  min-height: 100vh;
  padding: 24rpx 32rpx 60rpx;
  box-sizing: border-box;
  background-color: #fff9f0;
}

.loading {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 200rpx 40rpx;

  &__text {
    font-size: 26rpx;
    color: #8c8275;
  }
}

.hero {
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
    color: #b0713a;
    background-color: #fff3d6;
    border-radius: 999rpx;
  }

  &__tag--current {
    color: #2e9b60;
    background-color: #eaf9f0;
  }

  &__pet {
    display: flex;
    align-items: center;
    justify-content: center;
    height: 300rpx;
    margin-top: 8rpx;
  }

  &__pet-img {
    width: 280rpx;
    height: 280rpx;
  }

  &__name {
    display: block;
    font-size: 36rpx;
    font-weight: 600;
    color: #2f2a24;
    text-align: center;
  }

  &__stage {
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

.card {
  margin-top: 24rpx;
  padding: 32rpx;
  background-color: #ffffff;
  border-radius: 32rpx;
  box-shadow: 0 8rpx 24rpx rgba(76, 60, 34, 0.08);

  &__title {
    display: block;
    font-size: 30rpx;
    font-weight: 600;
    color: #2f2a24;
  }
}

.calendar {
  margin-top: 20rpx;

  &__week {
    display: flex;
  }

  &__weekday {
    width: 14.2857%;
    font-size: 22rpx;
    color: #b0a595;
    text-align: center;
  }

  &__grid {
    display: flex;
    flex-wrap: wrap;
    margin-top: 12rpx;
  }

  &__cell {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 14.2857%;
    height: 72rpx;
  }

  &__day {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 56rpx;
    height: 56rpx;
    border-radius: 50%;
  }

  &__day--checked {
    background-color: #3bb273;
  }

  &__day-text {
    font-size: 24rpx;
    color: #8c8275;
  }

  &__day--checked &__day-text {
    font-weight: 600;
    color: #ffffff;
  }
}

.badges {
  display: flex;
  gap: 16rpx;
  margin-top: 24rpx;
}

.badge {
  display: flex;
  flex: 1;
  flex-direction: column;
  align-items: center;

  &__icon {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 84rpx;
    height: 84rpx;
    background-color: #f3ede3;
    border-radius: 24rpx;
  }

  &__num {
    font-size: 28rpx;
    font-weight: 600;
    color: #b0a595;
  }

  &__label {
    margin-top: 10rpx;
    font-size: 22rpx;
    color: #b0a595;
  }

  &--lit &__icon {
    background-color: #fff3d6;
  }

  &--lit &__num {
    color: #b0713a;
  }

  &--lit &__label {
    font-weight: 600;
    color: #b0713a;
  }
}

.footer {
  display: flex;
  gap: 20rpx;
  margin-top: 40rpx;

  &__share {
    display: flex;
    flex: 1;
    align-items: center;
    justify-content: center;
    height: 96rpx;
    margin: 0;
    padding: 0;
    font-size: 28rpx;
    font-weight: 600;
    line-height: 1;
    color: #2e9b60;
    background-color: #ffffff;
    border: 2rpx solid #3bb273;
    border-radius: 24rpx;
  }

  &__share::after {
    border: none;
  }

  &__save {
    display: flex;
    flex: 1;
    align-items: center;
    justify-content: center;
    height: 96rpx;
    font-size: 28rpx;
    font-weight: 600;
    color: #ffffff;
    background-color: #3bb273;
    border-radius: 24rpx;
  }

  &__save--active {
    background-color: #2e9b60;
  }
}

.empty {
  padding: 72rpx 32rpx;
  text-align: center;
  background-color: #ffffff;
  border-radius: 32rpx;
  box-shadow: 0 8rpx 24rpx rgba(76, 60, 34, 0.08);

  &__pet {
    width: 200rpx;
    height: 200rpx;
  }

  &__title {
    display: block;
    margin-top: 12rpx;
    font-size: 30rpx;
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

.canvas {
  position: fixed;
  top: 0;
  left: -9999px;
  width: 600px;
  height: 800px;
}
</style>
