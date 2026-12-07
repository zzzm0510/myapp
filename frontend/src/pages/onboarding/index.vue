<template>
  <view class="onboarding">
    <view class="dots">
      <view
        v-for="item in 3"
        :key="item"
        :class="['dots__item', { 'dots__item--on': step >= item }]"
      />
    </view>

    <view class="onboarding__body">
      <view v-if="step === 1" class="step">
        <text class="step__title">先建立一个家庭</text>
        <text class="step__desc">家庭成员可以一起记录，数据只有你们能看到。</text>

        <view class="seg">
          <view
            :class="['seg__item', { 'seg__item--on': mode === 'create' }]"
            @tap="mode = 'create'"
          >
            创建家庭
          </view>
          <view
            :class="['seg__item', { 'seg__item--on': mode === 'join' }]"
            @tap="mode = 'join'"
          >
            加入家庭
          </view>
        </view>

        <view v-if="mode === 'create'" class="form">
          <view class="field">
            <text class="field__label">家庭名称</text>
            <input
              v-model="familyName"
              class="field__control"
              maxlength="12"
              placeholder="例如：豆豆的家"
              placeholder-class="field__placeholder"
            />
            <text v-if="familyError" class="field__error">{{ familyError }}</text>
          </view>

          <view class="field">
            <text class="field__label">宝宝昵称（可跳过）</text>
            <input
              v-model="babyName"
              class="field__control"
              maxlength="12"
              placeholder="例如：豆豆"
              placeholder-class="field__placeholder"
            />
          </view>

          <view class="field">
            <text class="field__label">宝宝生日（可跳过）</text>
            <picker mode="date" :value="babyBirthday" :end="today" @change="handleBirthdayChange">
              <view
                :class="[
                  'field__control',
                  { 'field__control--placeholder': !babyBirthday }
                ]"
              >
                {{ babyBirthday || '请选择生日' }}
              </view>
            </picker>
          </view>

          <view class="field">
            <text class="field__label">宝宝性别（可跳过）</text>
            <view class="gender">
              <view
                :class="['gender__item', { 'gender__item--on': babyGender === 1 }]"
                @tap="toggleGender(1)"
              >
                男宝
              </view>
              <view
                :class="['gender__item', { 'gender__item--on': babyGender === 2 }]"
                @tap="toggleGender(2)"
              >
                女宝
              </view>
            </view>
          </view>
        </view>

        <view v-else class="form">
          <view class="field">
            <text class="field__label">6 位邀请码</text>
            <input
              v-model="inviteCode"
              class="field__control field__control--code"
              maxlength="6"
              placeholder="例如 8K2M9Q"
              placeholder-class="field__placeholder"
              @input="handleInviteInput"
            />
            <text v-if="inviteError" class="field__error">{{ inviteError }}</text>
            <text class="field__tip">邀请码 24 小时内有效，仅可使用一次。</text>
          </view>
        </view>
      </view>

      <view v-else-if="step === 2" class="step">
        <text class="step__title">
          {{ mode === 'create' ? '领养一只小宠物' : '加入家里的成长' }}
        </text>
        <text class="step__desc">
          {{
            mode === 'create'
              ? '它会在你每次打卡时长大。'
              : '加入后会和家里的小芽龙一起长大。'
          }}
        </text>

        <view v-if="mode === 'create'" class="adopt">
          <image class="adopt__pet" :src="previewPet" mode="aspectFit" />
          <view class="colors">
            <view
              v-for="color in PET_COLORS"
              :key="color.value"
              :class="['colors__dot', { 'colors__dot--on': petColor === color.value }]"
              :style="{ backgroundColor: color.dot }"
              @tap="petColor = color.value"
            />
          </view>
          <text class="adopt__color">{{ currentColorLabel }}</text>
        </view>

        <view v-if="mode === 'create'" class="field">
          <text class="field__label">给它起个名字</text>
          <input
            v-model="petName"
            class="field__control"
            maxlength="8"
            placeholder="例如：小绿"
            placeholder-class="field__placeholder"
          />
        </view>

        <view v-else class="join-hint">
          <image
            class="join-hint__pet"
            src="/static/pets/pet_stage1_green.svg"
            mode="aspectFit"
          />
          <text class="join-hint__text">
            家庭宠物和习惯会直接同步，下一步确认后进入首页。
          </text>
        </view>
      </view>

      <view v-else class="step">
        <text class="step__title">
          {{ mode === 'create' ? '选择要养成的小习惯' : '确认加入家庭' }}
        </text>
        <text class="step__desc">
          {{
            mode === 'create'
              ? '先选 1–5 个，之后可以随时调整。'
              : '加入后直接使用家里已有的习惯。'
          }}
        </text>

        <template v-if="mode === 'create'">
          <view class="chips">
            <view
              v-for="habit in HABIT_TEMPLATES"
              :key="habit.id"
              :class="['chips__item', { 'chips__item--on': isHabitSelected(habit.id) }]"
              @tap="toggleHabit(habit.id)"
            >
              {{ habit.name }}
            </view>
          </view>
          <text v-if="habitError" class="field__error">{{ habitError }}</text>
          <text class="field__tip">已选择 {{ selectedHabitIds.length }} / 5 个</text>
        </template>
        <text v-else class="field__tip">
          完成加入后，首页会显示家庭已有的习惯和宠物。
        </text>
      </view>
    </view>

    <view class="footer">
      <view
        v-if="step > 1"
        class="footer__ghost"
        hover-class="footer__ghost--active"
        @tap="prevStep"
      >
        上一步
      </view>
      <view
        :class="['footer__primary', { 'footer__primary--loading': submitting }]"
        hover-class="footer__primary--active"
        @tap="nextStep"
      >
        {{ step === 3 ? (submitting ? '处理中…' : '完成，进首页') : '下一步' }}
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'

import { createFamily, joinFamily, updatePet } from '@/api/family'
import { createHabit } from '@/api/habits'
import { useFamilyStore } from '@/store/family'
import type { PetColor } from '@/types/api'
import { formatDate, showToast } from '@/utils/common'
import {
  saveOnboardingProfile,
  type FamilyMode,
  type OnboardingHabit
} from '@/utils/onboarding'
import { ApiRequestError } from '@/utils/request'

interface UniPickerEvent {
  detail: { value: string }
}

const PET_COLORS: Array<{ value: PetColor; label: string; dot: string }> = [
  { value: 'green', label: '嫩芽绿', dot: '#8BD8A8' },
  { value: 'orange', label: '胡萝卜橙', dot: '#FFC08A' },
  { value: 'blue', label: '晴空蓝', dot: '#9AD8FF' }
]

const HABIT_TEMPLATES: OnboardingHabit[] = [
  { id: 'meal', name: '好好吃饭', color: 'orange' },
  { id: 'toilet', name: '自己上厕所', color: 'green' },
  { id: 'toy', name: '收玩具', color: 'blue' },
  { id: 'sleep', name: '按时睡觉', color: 'yellow' },
  { id: 'shoes', name: '自己穿鞋', color: 'green' },
  { id: 'brush', name: '自己刷牙', color: 'blue' }
]

const familyStore = useFamilyStore()

const step = ref(1)
const mode = ref<FamilyMode>('create')
const familyName = ref('我的家庭')
const babyName = ref('')
const babyBirthday = ref('')
const babyGender = ref(0)
const inviteCode = ref('')
const petName = ref('小绿')
const petColor = ref<PetColor>('green')
const selectedHabitIds = ref<string[]>(['meal', 'toilet', 'toy'])

const familyError = ref('')
const inviteError = ref('')
const habitError = ref('')
const submitting = ref(false)

onLoad((options) => {
  const raw = options?.invite
  if (typeof raw === 'string') {
    const code = raw.trim().toUpperCase()
    if (/^[A-Z0-9]{6}$/.test(code)) {
      mode.value = 'join'
      inviteCode.value = code
    }
  }
})

const today = formatDate(new Date(), 'YYYY-MM-DD')

const previewPet = computed(() => `/static/pets/pet_stage1_${petColor.value}.svg`)
const currentColorLabel = computed(
  () => PET_COLORS.find((item) => item.value === petColor.value)?.label || ''
)

function handleBirthdayChange(event: UniPickerEvent) {
  babyBirthday.value = event.detail.value
}

function toggleGender(value: number) {
  babyGender.value = babyGender.value === value ? 0 : value
}

function handleInviteInput(payload: unknown) {
  const event = payload as {
    detail?: { value?: string }
    target?: { value?: string } | null
  }
  const raw =
    typeof event.detail?.value === 'string' ? event.detail.value : event.target?.value || ''
  inviteCode.value = raw
    .toUpperCase()
    .replace(/[^A-Z0-9]/g, '')
    .slice(0, 6)
}

function validateStepOne(): boolean {
  if (mode.value === 'create') {
    const name = familyName.value.trim()
    if (!name) {
      familyError.value = '请填写家庭名称'
      return false
    }
    familyName.value = name
    familyError.value = ''
    return true
  }

  const code = inviteCode.value.trim().toUpperCase()
  if (!/^[A-Z0-9]{6}$/.test(code)) {
    inviteError.value = '请输入 6 位字母或数字邀请码'
    return false
  }
  inviteCode.value = code
  inviteError.value = ''
  return true
}

function validateStepTwo(): boolean {
  if (mode.value === 'join') {
    return true
  }
  const name = petName.value.trim()
  if (name.length > 8) {
    showToast('名字最多 8 个字')
    return false
  }
  petName.value = name || '小绿'
  return true
}

function validateStepThree(): boolean {
  if (mode.value === 'join') {
    return true
  }
  if (selectedHabitIds.value.length === 0) {
    habitError.value = '至少选择一个习惯'
    return false
  }
  habitError.value = ''
  return true
}

function nextStep() {
  if (submitting.value) {
    return
  }
  if (step.value === 1 && !validateStepOne()) {
    return
  }
  if (step.value === 2 && !validateStepTwo()) {
    return
  }
  if (step.value === 3) {
    if (!validateStepThree()) {
      return
    }
    void finish()
    return
  }
  step.value += 1
}

function prevStep() {
  if (submitting.value) {
    return
  }
  if (step.value > 1) {
    step.value -= 1
  }
}

function isHabitSelected(id: string): boolean {
  return selectedHabitIds.value.includes(id)
}

function toggleHabit(id: string) {
  if (selectedHabitIds.value.includes(id)) {
    selectedHabitIds.value = selectedHabitIds.value.filter((item) => item !== id)
    habitError.value = ''
    return
  }
  if (selectedHabitIds.value.length >= 5) {
    showToast('最多选择 5 个习惯')
    return
  }
  selectedHabitIds.value = [...selectedHabitIds.value, id]
  habitError.value = ''
}

async function finish() {
  if (submitting.value) {
    return
  }
  if (!validateStepThree()) {
    return
  }
  submitting.value = true

  try {
    const isCreate = mode.value === 'create'
    let family = familyStore.family
    if (!family) {
      if (isCreate) {
        family = await createFamily({
          name: familyName.value.trim(),
          baby: {
            name: babyName.value.trim() || null,
            birthday: babyBirthday.value || null,
            gender: babyGender.value || null
          },
          pet_name: petName.value.trim() || '小绿',
          pet_color: petColor.value
        })
      } else {
        family = await joinFamily(inviteCode.value.trim())
      }
      familyStore.setFamily(family)
    }

    if (isCreate) {
      await updatePet({
        name: petName.value.trim() || '小绿',
        color: petColor.value
      })
      const refreshed = await familyStore.load(true, false)
      if (refreshed) {
        family = refreshed
      }
    }

    const habits = HABIT_TEMPLATES.filter((item) =>
      selectedHabitIds.value.includes(item.id)
    )
    if (isCreate) {
      for (const item of habits) {
        try {
          await createHabit({
            name: item.name,
            icon: item.id,
            color: item.color
          })
        } catch (error) {
          if (
            error instanceof ApiRequestError &&
            error.message.includes('已有同名习惯')
          ) {
            continue
          }
          throw error
        }
      }
    }

    saveOnboardingProfile({
      familyMode: mode.value,
      familyName: family?.name || familyName.value.trim(),
      babyName: babyName.value.trim(),
      babyBirthday: babyBirthday.value,
      babyGender: babyGender.value,
      inviteCode: mode.value === 'join' ? inviteCode.value.trim() : '',
      petName: family?.pet?.name || petName.value,
      petColor: (family?.pet?.color as PetColor) || petColor.value,
      habits: isCreate ? habits.map((item) => ({ ...item, active: true })) : []
    })

    showToast('领养成功，开始养成吧', 'success')
    setTimeout(() => {
      uni.switchTab({ url: '/pages/index/index' })
    }, 700)
  } catch (error) {
    console.error('完成引导失败', error)
  } finally {
    submitting.value = false
  }
}
</script>

<style lang="scss">
.onboarding {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  padding: 120rpx 40rpx calc(env(safe-area-inset-bottom) + 40rpx);
  box-sizing: border-box;
  background-color: #fff9f0;

  &__body {
    flex: 1;
  }
}

.dots {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12rpx;

  &__item {
    width: 14rpx;
    height: 14rpx;
    background-color: #eaddc8;
    border-radius: 999rpx;
    transition: width 0.2s ease, background-color 0.2s ease;

    &--on {
      width: 40rpx;
      background-color: #3bb273;
    }
  }
}

.step {
  padding-top: 48rpx;

  &__title {
    display: block;
    font-size: 44rpx;
    font-weight: 600;
    color: #2f2a24;
  }

  &__desc {
    display: block;
    margin-top: 14rpx;
    font-size: 26rpx;
    line-height: 1.6;
    color: #8c8275;
  }
}

.seg {
  display: flex;
  margin-top: 32rpx;
  padding: 8rpx;
  background-color: #f3eadb;
  border-radius: 24rpx;

  &__item {
    flex: 1;
    padding: 20rpx 0;
    font-size: 26rpx;
    font-weight: 600;
    color: #8c8275;
    text-align: center;
    border-radius: 18rpx;
  }

  &__item--on {
    color: #2e9b60;
    background-color: #ffffff;
    box-shadow: 0 4rpx 12rpx rgba(76, 60, 34, 0.08);
  }
}

.form {
  margin-top: 32rpx;
}

.field {
  margin-bottom: 28rpx;

  &__label {
    display: block;
    margin-bottom: 12rpx;
    font-size: 24rpx;
    color: #8c8275;
  }

  &__control {
    width: 100%;
    height: 96rpx;
    padding: 0 28rpx;
    box-sizing: border-box;
    font-size: 30rpx;
    line-height: 96rpx;
    color: #2f2a24;
    background-color: #ffffff;
    border: 2rpx solid #f1e7d9;
    border-radius: 24rpx;
  }

  &__control--placeholder {
    color: #b0a595;
  }

  &__control--code {
    font-weight: 600;
    letter-spacing: 8rpx;
  }

  &__placeholder {
    color: #b0a595;
  }

  &__error {
    display: block;
    margin-top: 10rpx;
    font-size: 22rpx;
    color: #e5533d;
  }

  &__tip {
    display: block;
    margin-top: 10rpx;
    font-size: 22rpx;
    color: #b0a595;
  }
}

.gender {
  display: flex;
  gap: 20rpx;

  &__item {
    flex: 1;
    padding: 24rpx 0;
    font-size: 28rpx;
    color: #2f2a24;
    text-align: center;
    background-color: #ffffff;
    border: 2rpx solid #f1e7d9;
    border-radius: 24rpx;
  }

  &__item--on {
    font-weight: 600;
    color: #2e9b60;
    background-color: #eaf9f0;
    border-color: #3bb273;
  }
}

.adopt {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-top: 32rpx;
  padding: 32rpx 24rpx;
  background-color: #ffffff;
  border-radius: 32rpx;
  box-shadow: 0 8rpx 24rpx rgba(76, 60, 34, 0.08);

  &__pet {
    width: 400rpx;
    height: 400rpx;
  }

  &__color {
    margin-top: 16rpx;
    font-size: 24rpx;
    color: #8c8275;
  }
}

.colors {
  display: flex;
  align-items: center;
  gap: 24rpx;
  margin-top: 8rpx;

  &__dot {
    width: 56rpx;
    height: 56rpx;
    box-sizing: border-box;
    border: 4rpx solid transparent;
    border-radius: 50%;
  }

  &__dot--on {
    border-color: #2f2a24;
    box-shadow: inset 0 0 0 6rpx #ffffff;
  }
}

.join-hint {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-top: 36rpx;
  padding: 40rpx 24rpx;
  text-align: center;
  background-color: #ffffff;
  border-radius: 32rpx;
  box-shadow: 0 8rpx 24rpx rgba(76, 60, 34, 0.08);

  &__pet {
    width: 280rpx;
    height: 280rpx;
  }

  &__text {
    margin-top: 16rpx;
    font-size: 26rpx;
    line-height: 1.6;
    color: #8c8275;
  }
}

.chips {
  display: flex;
  flex-wrap: wrap;
  gap: 20rpx;
  margin-top: 32rpx;

  &__item {
    padding: 22rpx 30rpx;
    font-size: 28rpx;
    color: #2f2a24;
    background-color: #ffffff;
    border: 2rpx solid #f1e7d9;
    border-radius: 999rpx;
  }

  &__item--on {
    font-weight: 600;
    color: #2e9b60;
    background-color: #eaf9f0;
    border-color: #3bb273;
  }
}

.footer {
  display: flex;
  gap: 20rpx;
  margin-top: 48rpx;

  &__ghost {
    display: flex;
    flex: 0 0 200rpx;
    align-items: center;
    justify-content: center;
    height: 96rpx;
    font-size: 30rpx;
    color: #8c8275;
    background-color: #ffffff;
    border: 2rpx solid #f1e7d9;
    border-radius: 24rpx;
  }

  &__ghost--active {
    background-color: #f6eee1;
  }

  &__primary {
    display: flex;
    flex: 1;
    align-items: center;
    justify-content: center;
    height: 96rpx;
    font-size: 32rpx;
    font-weight: 600;
    color: #ffffff;
    background-color: #3bb273;
    border-radius: 24rpx;
  }

  &__primary--active {
    background-color: #2e9b60;
  }

  &__primary--loading {
    opacity: 0.7;
  }
}
</style>
