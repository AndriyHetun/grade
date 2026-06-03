import { useQuery } from '@tanstack/react-query'
import * as api from '@/api/units.api'

export function useUnitsTree() {
  return useQuery({ queryKey: ['units', 'tree'], queryFn: api.listUnitsTree })
}

export function useUnitsFlat() {
  return useQuery({ queryKey: ['units', 'flat'], queryFn: api.listUnitsFlat })
}

export function useUnitStaffing(id: number | null) {
  return useQuery({
    queryKey: ['units', 'staffing', id],
    queryFn: () => api.getUnitStaffing(id!),
    enabled: id !== null,
  })
}
