import { api } from './axios'
import type { Unit, UnitStaffing } from '@/types'

export async function listUnitsTree(): Promise<Unit[]> {
  const { data } = await api.get<Unit[]>('/api/units')
  return data
}

export async function listUnitsFlat(): Promise<Unit[]> {
  const { data } = await api.get<Unit[]>('/api/units/flat')
  return data
}

export async function createUnit(payload: Partial<Unit>): Promise<Unit> {
  const { data } = await api.post<Unit>('/api/units', payload)
  return data
}

export async function updateUnit(id: number, payload: Partial<Unit>): Promise<Unit> {
  const { data } = await api.put<Unit>(`/api/units/${id}`, payload)
  return data
}

export async function deleteUnit(id: number): Promise<void> {
  await api.delete(`/api/units/${id}`)
}

export async function getUnitStaffing(id: number): Promise<UnitStaffing> {
  const { data } = await api.get<UnitStaffing>(`/api/units/${id}/staffing`)
  return data
}
