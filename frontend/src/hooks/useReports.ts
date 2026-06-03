import { useMutation } from '@tanstack/react-query'
import * as api from '@/api/reports.api'

export function useDownloadPersonnelList() {
  return useMutation({ mutationFn: api.downloadPersonnelList })
}
export function useDownloadStaffing() {
  return useMutation({ mutationFn: api.downloadStaffing })
}
export function useDownloadAbsences() {
  return useMutation({ mutationFn: api.downloadAbsences })
}
export function useDownloadContractsExpiring() {
  return useMutation({ mutationFn: api.downloadContractsExpiring })
}
export function useDownloadStroyovaZapyska() {
  return useMutation({ mutationFn: api.downloadStroyovaZapyska })
}
export function useDownloadLeaveSchedule() {
  return useMutation({ mutationFn: api.downloadLeaveSchedule })
}
export function useDownloadVacancies() {
  return useMutation({ mutationFn: api.downloadVacancies })
}
