import { api } from './axios'
import type { DashboardStats } from '@/types'

export async function getStats(): Promise<DashboardStats> {
  const { data } = await api.get<DashboardStats>('/api/dashboard/stats')
  return data
}
