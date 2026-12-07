<template>
  <view class="page">
    <view class="hero">
      <text class="hero__title">myapp</text>
      <text class="hero__desc">uni-app + Vue3 + TypeScript</text>
    </view>

    <view class="card">
      <view class="card__head">
        <text class="card__title">后端连通状态</text>
        <wd-tag :type="statusType" variant="plain">{{ statusText }}</wd-tag>
      </view>

      <view class="card__row">
        <text class="label">接口</text>
        <text class="value">GET /api/health</text>
      </view>
      <view class="card__row">
        <text class="label">地址</text>
        <text class="value">{{ envConfig.baseURL }}</text>
      </view>
      <view class="card__row">
        <text class="label">最近检测</text>
        <text class="value">{{ checkedAt || '--' }}</text>
      </view>

      <wd-button
        type="primary"
        block
        custom-class="btn-spacing"
        :loading="loading"
        @click="checkHealth"
      >
        重新检测
      </wd-button>
    </view>

    <view class="card">
      <text class="card__title">快速入口</text>
      <wd-cell-group border custom-class="cell-spacing">
        <wd-cell title="我的" label="登录与用户信息" is-link @click="goMine" />
        <wd-cell title="接口文档" label="查看后端 OpenAPI" is-link @click="openDocs" />
      </wd-cell-group>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'

import { getHealth } from '@/api/health'
import { envConfig } from '@/config/env'
import { formatDate } from '@/utils/common'

const loading = ref(false)
const online = ref(false)
const checkedAt = ref('')

const statusText = computed(() => (online.value ? '正常' : '未连接'))
const statusType = computed<'success' | 'danger'>(() => (online.value ? 'success' : 'danger'))

async function checkHealth() {
  loading.value = true
  try {
    await getHealth()
    online.value = true
  } catch {
    online.value = false
  } finally {
    loading.value = false
    checkedAt.value = formatDate(new Date())
  }
}

function goMine() {
  uni.switchTab({ url: '/pages/mine/mine' })
}

function openDocs() {
  uni.setClipboardData({ data: `${envConfig.baseURL}/docs` })
}

onMounted(checkHealth)
</script>

<style lang="scss">
.page {
  min-height: 100vh;
  padding: 32rpx;
  box-sizing: border-box;
}

.hero {
  padding: 40rpx 8rpx 32rpx;

  &__title {
    display: block;
    font-size: 52rpx;
    font-weight: 600;
    color: #1f2329;
  }

  &__desc {
    display: block;
    margin-top: 12rpx;
    font-size: 26rpx;
    color: #8f959e;
  }
}

.card {
  margin-bottom: 28rpx;
  padding: 32rpx;
  background-color: #ffffff;
  border-radius: 24rpx;

  &__head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 24rpx;
  }

  &__title {
    font-size: 30rpx;
    font-weight: 600;
    color: #1f2329;
  }

  &__row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 14rpx 0;
    font-size: 26rpx;
  }
}

.label {
  color: #8f959e;
}

.value {
  max-width: 440rpx;
  color: #1f2329;
  text-align: right;
  word-break: break-all;
}

.btn-spacing {
  margin-top: 28rpx;
}

.cell-spacing {
  margin-top: 16rpx;
}
</style>
