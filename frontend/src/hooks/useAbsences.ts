import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import * as api from '@/api/absences.api'
import type { AbsenceListParams } from '@/api/absences.api'

export function useAbsences(params: AbsenceListParams) {
  return useQuery({
    queryKey: ['absences', params],
    queryFn: () => api.listAbsences(params),
  })
}

export function usePersonAbsences(personnelId: number | null) {
  return useQuery({
    queryKey: ['absences', 'person', personnelId],
    queryFn: () => api.listForPerson(personnelId!),
    enabled: personnelId !== null,
  })
}

export function useCreateAbsence(personnelId: number) {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (payload: Parameters<typeof api.createAbsence>[1]) =>
      api.createAbsence(personnelId, payload),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['absences'] })
      qc.invalidateQueries({ queryKey: ['personnel', personnelId] })
    },
  })
}

export function useDeleteAbsence(personnelId: number) {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (absenceId: number) => api.deleteAbsence(personnelId, absenceId),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['absences'] })
      qc.invalidateQueries({ queryKey: ['personnel', personnelId] })
    },
  })
}
