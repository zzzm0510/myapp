import type { ArchiveDetail, ArchiveSummary } from '@/types/api'
import { request } from '@/utils/request'

export function listArchives(silent = false): Promise<ArchiveSummary[]> {
  return request<ArchiveSummary[]>({
    url: '/api/archives',
    showError: !silent
  })
}

export function getArchiveDetail(month: string): Promise<ArchiveDetail> {
  return request<ArchiveDetail>({
    url: `/api/archives/${month}`,
    showError: false
  })
}
