<script setup lang="ts">
import { onHide, onLaunch, onShow } from '@dcloudio/uni-app'

import { useFamilyStore } from '@/store/family'
import { ApiRequestError, getToken } from '@/utils/request'

onLaunch(async () => {
  if (!getToken()) {
    uni.reLaunch({ url: '/pages/login/login' })
    return
  }

  const familyStore = useFamilyStore()
  try {
    const family = await familyStore.load(false, true)
    if (!family) {
      uni.reLaunch({ url: '/pages/onboarding/index' })
    }
  } catch (error) {
    if (error instanceof ApiRequestError && error.code === 1001) {
      return
    }
    console.error('应用初始化失败', error)
  }
})

onShow(() => {
  console.log('App Show')
})

onHide(() => {
  console.log('App Hide')
})
</script>

<style lang="scss">
page {
  background-color: #fff9f0;
  color: #2f2a24;
  font-size: 28rpx;
}
</style>
