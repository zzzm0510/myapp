import { computed, ref } from 'vue'
import { defineStore } from 'pinia'

import { getFamilyMe } from '@/api/family'
import type { FamilyMe } from '@/types/api'
import { ApiRequestError } from '@/utils/request'

export const useFamilyStore = defineStore('family', () => {
  const family = ref<FamilyMe | null>(null)
  const loading = ref(false)
  const loaded = ref(false)

  const hasFamily = computed(() => Boolean(family.value))

  async function load(force = false, silent = true): Promise<FamilyMe | null> {
    if (loading.value) {
      return family.value
    }
    if (loaded.value && !force) {
      return family.value
    }

    loading.value = true
    try {
      family.value = await getFamilyMe(silent)
      loaded.value = true
      return family.value
    } catch (error) {
      if (error instanceof ApiRequestError && error.code === 1002) {
        family.value = null
        loaded.value = true
        return null
      }
      throw error
    } finally {
      loading.value = false
    }
  }

  function setFamily(value: FamilyMe | null): void {
    family.value = value
    loaded.value = true
  }

  function clear(): void {
    family.value = null
    loaded.value = false
  }

  return {
    family,
    loading,
    loaded,
    hasFamily,
    load,
    setFamily,
    clear
  }
})
