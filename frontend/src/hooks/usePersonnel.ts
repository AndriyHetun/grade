import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import * as api from '@/api/personnel.api'
import type { PersonnelListParams } from '@/api/personnel.api'

export function usePersonnelList(params: PersonnelListParams) {
  return useQuery({
    queryKey: ['personnel', params],
    queryFn: () => api.listPersonnel(params),
  })
}

export function usePersonnel(id: number | null) {
  return useQuery({
    queryKey: ['personnel', id],
    queryFn: () => api.getPersonnel(id!),
    enabled: typeof id === 'number' && Number.isFinite(id),
  })
}

export function useCreatePersonnel() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: api.createPersonnel,
    onSuccess: () => qc.invalidateQueries({ queryKey: ['personnel'] }),
  })
}

export function useUpdatePersonnel(id: number) {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (payload: Parameters<typeof api.updatePersonnel>[1]) =>
      api.updatePersonnel(id, payload),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['personnel'] })
      qc.invalidateQueries({ queryKey: ['personnel', id] })
    },
  })
}

export function useDeletePersonnel() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: api.deletePersonnel,
    onSuccess: () => qc.invalidateQueries({ queryKey: ['personnel'] }),
  })
}
