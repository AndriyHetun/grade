import { api } from './axios'
import type { PersonnelEvent } from '@/types'

export async function listPersonEvents(personnelId: number): Promise<PersonnelEvent[]> {
  const { data } = await api.get<PersonnelEvent[]>(`/api/personnel/${personnelId}/events`)
  return data
}

export async function createPersonEvent(
  personnelId: number,
  payload: Partial<PersonnelEvent>,
): Promise<PersonnelEvent> {
  const { data } = await api.post<PersonnelEvent>(`/api/personnel/${personnelId}/events`, payload)
  return data
}
