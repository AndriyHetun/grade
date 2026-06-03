import { api } from './axios'
import type { Position } from '@/types'

export async function listPositions(unitId?: number): Promise<Position[]> {
  const { data } = await api.get<Position[]>('/api/positions', {
    params: unitId !== undefined ? { unit_id: unitId } : undefined,
  })
  return data
}

export async function createPosition(payload: Partial<Position>): Promise<Position> {
  const { data } = await api.post<Position>('/api/positions', payload)
  return data
}

export async function updatePosition(id: number, payload: Partial<Position>): Promise<Position> {
  const { data } = await api.put<Position>(`/api/positions/${id}`, payload)
  return data
}

export async function deletePosition(id: number): Promise<void> {
  await api.delete(`/api/positions/${id}`)
}
