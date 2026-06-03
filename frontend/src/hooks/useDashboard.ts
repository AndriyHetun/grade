import { useQuery } from '@tanstack/react-query'
import { getStats } from '@/api/dashboard.api'

export function useDashboard() {
  return useQuery({ queryKey: ['dashboard', 'stats'], queryFn: getStats })
}
