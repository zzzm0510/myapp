<template>
  <view class="family">
    <view v-if="!family && loading" class="family-state">
      <text class="family-state__text">正在加载家庭信息…</text>
    </view>
    <view v-else-if="!family" class="family-state">
      <text class="family-state__text">{{ loadError || '家庭信息加载失败' }}</text>
      <text class="family-state__retry" @tap="loadFamily">重新加载</text>
    </view>

    <template v-else>
      <view class="family-head">
        <view class="family-head__badge">家</view>
        <view class="family-head__info">
          <text class="family-head__name">{{ familyName }}</text>
          <text class="family-head__desc">{{ memberCount }} 位成员 · 一起记录小习惯</text>
        </view>
      </view>

      <view class="card">
        <text class="card__title">邀请家人</text>
        <text class="card__desc">把邀请码发给家人，一起记录宝宝的习惯。</text>

        <template v-if="isOwner">
          <view class="invite">
            <text
              v-for="(char, index) in inviteChars"
              :key="index"
              :class="['invite__char', { 'invite__char--empty': !invite }]"
            >
              {{ char }}
            </text>
          </view>

          <view v-if="invite" class="invite__meta">
            <text class="invite__expiry">{{ inviteExpiryText }}</text>
            <text class="invite__renew" @tap="generateInvite">重新生成</text>
          </view>

          <view v-if="invite" class="invite__actions">
            <view
              class="invite__copy"
              hover-class="invite__copy--active"
              @tap="copyInviteCode"
            >
              复制邀请码
            </view>
            <button class="invite__share" open-type="share">微信邀请</button>
          </view>
          <view v-else class="invite__actions">
            <view
              :class="['invite__generate', { 'invite__generate--loading': inviteLoading }]"
              @tap="generateInvite"
            >
              {{ inviteLoading ? '生成中…' : '生成邀请码' }}
            </view>
          </view>

          <text class="invite__tip">邀请码 24 小时内有效，仅可使用一次。</text>
        </template>
        <text v-else class="invite__member-tip">
          邀请新成员请联系家庭管理员生成邀请码。
        </text>
      </view>

      <view class="card">
        <view class="card__head">
          <text class="card__title">家庭成员</text>
          <text class="card__count">{{ memberCount }} 人</text>
        </view>

        <view
          v-for="member in members"
          :key="member.user_id"
          class="member"
        >
          <view class="member__avatar">
            <image
              v-if="member.avatar_url"
              class="member__avatar-img"
              :src="member.avatar_url"
              mode="aspectFill"
            />
            <text v-else>{{ memberInitial(member) }}</text>
          </view>
          <view class="member__info">
            <view class="member__name-row">
              <text class="member__name">{{ member.nickname || '微信用户' }}</text>
              <text v-if="isSelf(member)" class="member__self">我</text>
            </view>
            <text class="member__desc">{{ memberDesc(member) }}</text>
          </view>
          <text
            :class="[
              'member__role',
              { 'member__role--owner': member.role === 'owner' }
            ]"
          >
            {{ member.role === 'owner' ? '管理员' : '成员' }}
          </text>
          <text
            v-if="isOwner && member.role !== 'owner'"
            class="member__remove"
            @tap.stop="handleRemove(member)"
          >
            移除
          </text>
        </view>

        <text v-if="memberCount < 2" class="member__hint">
          还没有其他成员，邀请家人一起记录吧。
        </text>
      </view>

      <view class="card">
        <text class="card__title">家庭管理</text>

        <view
          v-if="isOwner && otherMembers.length > 0"
          class="action"
          @tap="handleTransfer"
        >
          <view>
            <text class="action__title">转让管理员</text>
            <text class="action__desc">把管理员身份转给其他家庭成员</text>
          </view>
          <text class="action__arrow">›</text>
        </view>

        <view
          v-if="isOwner && otherMembers.length === 0"
          class="action action--disabled"
          @tap="handleTransfer"
        >
          <view>
            <text class="action__title">转让管理员</text>
            <text class="action__desc">暂无其他成员可转让</text>
          </view>
          <text class="action__arrow">›</text>
        </view>

        <view v-if="isOwner" class="action" @tap="handleDissolve">
          <view>
            <text class="action__title action__title--danger">解散家庭</text>
            <text class="action__desc">解散后家庭成员将无法继续一起记录</text>
          </view>
          <text class="action__arrow">›</text>
        </view>

        <view v-else class="action" @tap="handleLeave">
          <view>
            <text class="action__title action__title--danger">退出家庭</text>
            <text class="action__desc">退出后可凭新的邀请码重新加入</text>
          </view>
          <text class="action__arrow">›</text>
        </view>
      </view>
    </template>
  </view>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { onShareAppMessage, onShow } from '@dcloudio/uni-app'
import { storeToRefs } from 'pinia'

import {
  createInvite,
  dissolveFamily,
  leaveFamily,
  removeMember,
  transferOwner
} from '@/api/family'
import { useFamilyStore } from '@/store/family'
import { useUserStore } from '@/store/user'
import type { FamilyMember, InviteInfo } from '@/types/api'
import { showToast } from '@/utils/common'
import { clearOnboardingProfile } from '@/utils/onboarding'
import { ApiRequestError } from '@/utils/request'

const INVITE_KEY = 'myapp_invite_code'

const familyStore = useFamilyStore()
const { family, loading } = storeToRefs(familyStore)
const userStore = useUserStore()
const { user } = storeToRefs(userStore)

const invite = ref<InviteInfo | null>(null)
const loadError = ref('')
const inviteLoading = ref(false)
const actionLoading = ref(false)

const currentUserId = computed(() => user.value?.id ?? 0)
const familyName = computed(() => family.value?.name || '我的家庭')
const isOwner = computed(() => family.value?.role === 'owner')
const members = computed(() => family.value?.members ?? [])
const memberCount = computed(() => members.value.length)
const otherMembers = computed(() =>
  members.value.filter((member) => member.role !== 'owner' && !isSelf(member))
)

const inviteChars = computed(() =>
  invite.value ? invite.value.code.split('') : ['·', '·', '·', '·', '·', '·']
)

const inviteExpiryText = computed(() => {
  if (!invite.value) {
    return ''
  }
  const date = new Date(invite.value.expires_at)
  if (Number.isNaN(date.getTime())) {
    return '24 小时内有效'
  }
  const pad = (value: number) => String(value).padStart(2, '0')
  return `${pad(date.getMonth() + 1)}-${pad(date.getDate())} ${pad(
    date.getHours()
  )}:${pad(date.getMinutes())} 前有效`
})

function isSelf(member: FamilyMember): boolean {
  return member.user_id === currentUserId.value
}

function memberInitial(member: FamilyMember): string {
  return member.nickname ? member.nickname.slice(0, 1) : '我'
}

function memberDesc(member: FamilyMember): string {
  return member.role === 'owner' ? '创建者 · 家庭管理员' : '家庭成员'
}

async function loadFamily() {
  loadError.value = ''
  try {
    const data = await familyStore.load(true, true)
    if (!data) {
      uni.reLaunch({ url: '/pages/onboarding/index' })
      return
    }
    if (!user.value) {
      userStore.fetchMe().catch(() => undefined)
    }
  } catch (error) {
    if (error instanceof ApiRequestError && error.code === 1002) {
      uni.reLaunch({ url: '/pages/onboarding/index' })
      return
    }
    console.error('加载家庭信息失败', error)
    loadError.value = '家庭信息加载失败，请检查网络后重试'
  }
}

async function generateInvite() {
  if (!isOwner.value || inviteLoading.value) {
    return
  }
  inviteLoading.value = true
  try {
    invite.value = await createInvite()
    showToast('邀请码已生成')
  } catch (error) {
    console.error('生成邀请码失败', error)
  } finally {
    inviteLoading.value = false
  }
}

function copyInviteCode() {
  if (!invite.value) {
    showToast('请先生成邀请码')
    return
  }
  uni.setClipboardData({
    data: invite.value.code,
    success: () => {
      showToast('邀请码已复制')
    }
  })
}

function handleTransfer() {
  if (!isOwner.value || actionLoading.value) {
    return
  }
  if (otherMembers.value.length === 0) {
    showToast('暂无其他成员可转让')
    return
  }
  uni.showActionSheet({
    itemList: otherMembers.value.map((member) => member.nickname || '微信用户'),
    success: (sheet) => {
      const target = otherMembers.value[sheet.tapIndex]
      if (!target) {
        return
      }
      uni.showModal({
        title: '转让管理员',
        content: `确定把管理员转让给「${target.nickname}」吗？转让后你将成为普通成员。`,
        success: async (res) => {
          if (!res.confirm) {
            return
          }
          actionLoading.value = true
          try {
            await transferOwner(target.user_id)
            await loadFamily()
            showToast('已转让管理员')
          } catch (error) {
            console.error('转让管理员失败', error)
          } finally {
            actionLoading.value = false
          }
        }
      })
    }
  })
}

function handleRemove(member: FamilyMember) {
  if (!isOwner.value || actionLoading.value) {
    return
  }
  uni.showModal({
    title: '移除成员',
    content: `确定将「${member.nickname || '该成员'}」移出家庭吗？`,
    confirmColor: '#E5533D',
    success: async (res) => {
      if (!res.confirm) {
        return
      }
      actionLoading.value = true
      try {
        await removeMember(member.user_id)
        await loadFamily()
        showToast('已移除成员')
      } catch (error) {
        console.error('移除成员失败', error)
      } finally {
        actionLoading.value = false
      }
    }
  })
}

function resetLocalFamily() {
  familyStore.clear()
  clearOnboardingProfile()
  uni.removeStorageSync(INVITE_KEY)
}

function handleDissolve() {
  if (!isOwner.value || actionLoading.value) {
    return
  }
  uni.showModal({
    title: '解散家庭',
    content: '解散后家庭成员将无法继续一起记录，确定要解散吗？',
    confirmColor: '#E5533D',
    success: (first) => {
      if (!first.confirm) {
        return
      }
      uni.showModal({
        title: '再次确认',
        content: '家庭、宠物、习惯和打卡记录都会被删除，且无法恢复。',
        confirmText: '确认解散',
        confirmColor: '#E5533D',
        success: async (second) => {
          if (!second.confirm) {
            return
          }
          actionLoading.value = true
          try {
            await dissolveFamily()
            resetLocalFamily()
            showToast('家庭已解散')
            setTimeout(() => {
              uni.reLaunch({ url: '/pages/onboarding/index' })
            }, 600)
          } catch (error) {
            console.error('解散家庭失败', error)
          } finally {
            actionLoading.value = false
          }
        }
      })
    }
  })
}

function handleLeave() {
  if (actionLoading.value) {
    return
  }
  uni.showModal({
    title: '退出家庭',
    content: '退出后需要新的邀请码才能重新加入，确定退出吗？',
    confirmColor: '#E5533D',
    success: async (res) => {
      if (!res.confirm) {
        return
      }
      actionLoading.value = true
      try {
        await leaveFamily()
        resetLocalFamily()
        showToast('已退出家庭')
        setTimeout(() => {
          uni.reLaunch({ url: '/pages/onboarding/index' })
        }, 600)
      } catch (error) {
        console.error('退出家庭失败', error)
      } finally {
        actionLoading.value = false
      }
    }
  })
}

onShareAppMessage(() => ({
  title: `邀请你加入「${familyName.value}」一起养成小习惯`,
  path: invite.value
    ? `/pages/login/login?invite=${invite.value.code}`
    : '/pages/login/login'
}))

onShow(() => {
  void loadFamily()
})
</script>

<style lang="scss">
.family {
  min-height: 100vh;
  padding: 24rpx 32rpx 60rpx;
  box-sizing: border-box;
  background-color: #fff9f0;
}

.family-state {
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

.family-head {
  display: flex;
  align-items: center;
  padding: 32rpx;
  background-color: #ffffff;
  border-radius: 32rpx;
  box-shadow: 0 8rpx 24rpx rgba(76, 60, 34, 0.08);

  &__badge {
    display: flex;
    flex: none;
    align-items: center;
    justify-content: center;
    width: 96rpx;
    height: 96rpx;
    font-size: 40rpx;
    font-weight: 700;
    color: #2e9b60;
    background-color: #eaf9f0;
    border-radius: 28rpx;
  }

  &__info {
    min-width: 0;
    margin-left: 24rpx;
  }

  &__name {
    display: block;
    font-size: 38rpx;
    font-weight: 600;
    color: #2f2a24;
  }

  &__desc {
    display: block;
    margin-top: 10rpx;
    font-size: 24rpx;
    color: #8c8275;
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
    align-items: center;
    justify-content: space-between;
  }

  &__title {
    display: block;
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

  &__count {
    font-size: 24rpx;
    color: #8c8275;
  }
}

.invite {
  display: flex;
  justify-content: center;
  gap: 16rpx;
  margin-top: 28rpx;

  &__char {
    width: 76rpx;
    height: 92rpx;
    font-size: 36rpx;
    font-weight: 700;
    line-height: 92rpx;
    color: #2e9b60;
    text-align: center;
    background-color: #f3fbf6;
    border: 2rpx solid #d5efe0;
    border-radius: 18rpx;
  }

  &__char--empty {
    color: #d9cfc0;
    background-color: #fdf8f0;
    border-color: #f1e7d9;
  }

  &__meta {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-top: 16rpx;
  }

  &__expiry {
    font-size: 22rpx;
    color: #b0a595;
  }

  &__renew {
    font-size: 22rpx;
    font-weight: 600;
    color: #2e9b60;
  }

  &__actions {
    display: flex;
    gap: 20rpx;
    margin-top: 28rpx;
  }

  &__copy {
    display: flex;
    flex: 1;
    align-items: center;
    justify-content: center;
    height: 88rpx;
    font-size: 28rpx;
    font-weight: 600;
    color: #2e9b60;
    background-color: #ffffff;
    border: 2rpx solid #3bb273;
    border-radius: 24rpx;
  }

  &__copy--active {
    background-color: #eaf9f0;
  }

  &__share {
    display: flex;
    flex: 1;
    align-items: center;
    justify-content: center;
    height: 88rpx;
    margin: 0;
    padding: 0;
    font-size: 28rpx;
    font-weight: 600;
    line-height: 1;
    color: #ffffff;
    background-color: #3bb273;
    border: none;
    border-radius: 24rpx;
  }

  &__share::after {
    border: none;
  }

  &__generate {
    display: flex;
    flex: 1;
    align-items: center;
    justify-content: center;
    height: 88rpx;
    font-size: 28rpx;
    font-weight: 600;
    color: #ffffff;
    background-color: #3bb273;
    border-radius: 24rpx;
  }

  &__generate--loading {
    opacity: 0.6;
  }

  &__tip {
    display: block;
    margin-top: 20rpx;
    font-size: 22rpx;
    color: #b0a595;
  }

  &__member-tip {
    display: block;
    margin-top: 24rpx;
    padding: 24rpx;
    font-size: 24rpx;
    line-height: 1.6;
    color: #8c8275;
    background-color: #fdf8f0;
    border-radius: 20rpx;
  }
}

.member {
  display: flex;
  align-items: center;
  padding: 26rpx 0 0;

  & + & {
    margin-top: 20rpx;
    padding-top: 26rpx;
    border-top: 2rpx solid #f7f0e5;
  }

  &__avatar {
    display: flex;
    flex: none;
    align-items: center;
    justify-content: center;
    width: 80rpx;
    height: 80rpx;
    overflow: hidden;
    font-size: 30rpx;
    font-weight: 600;
    color: #b0713a;
    background-color: #ffe3c7;
    border-radius: 50%;
  }

  &__avatar-img {
    width: 100%;
    height: 100%;
  }

  &__info {
    flex: 1;
    min-width: 0;
    margin-left: 20rpx;
  }

  &__name-row {
    display: flex;
    align-items: center;
    min-width: 0;
  }

  &__name {
    overflow: hidden;
    font-size: 30rpx;
    font-weight: 600;
    color: #2f2a24;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  &__self {
    flex: none;
    margin-left: 10rpx;
    padding: 2rpx 10rpx;
    font-size: 18rpx;
    color: #2e9b60;
    background-color: #eaf9f0;
    border-radius: 999rpx;
  }

  &__desc {
    display: block;
    margin-top: 6rpx;
    font-size: 22rpx;
    color: #8c8275;
  }

  &__role {
    flex: none;
    padding: 8rpx 18rpx;
    font-size: 22rpx;
    color: #2e9b60;
    background-color: #eaf9f0;
    border-radius: 999rpx;
  }

  &__role--owner {
    color: #b0713a;
    background-color: #fff3d6;
  }

  &__remove {
    flex: none;
    margin-left: 16rpx;
    font-size: 22rpx;
    color: #e5533d;
  }

  &__hint {
    display: block;
    margin-top: 24rpx;
    padding-top: 24rpx;
    font-size: 22rpx;
    color: #b0a595;
    border-top: 2rpx solid #f7f0e5;
  }
}

.action {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 28rpx 0;
  border-bottom: 2rpx solid #f7f0e5;

  &:last-child {
    padding-bottom: 0;
    border-bottom: none;
  }

  &--disabled {
    opacity: 0.55;
  }

  &__title {
    display: block;
    font-size: 28rpx;
    font-weight: 600;
    color: #2f2a24;
  }

  &__title--danger {
    color: #e5533d;
  }

  &__desc {
    display: block;
    margin-top: 6rpx;
    font-size: 22rpx;
    color: #8c8275;
  }

  &__arrow {
    flex: none;
    margin-left: 16rpx;
    font-size: 32rpx;
    color: #c9bfae;
  }
}
</style>
