import { api } from './axios'
import type { Absence, AbsenceType } from '@/types'

export interface AbsenceListParams {
  unit_id?: number
  type?: AbsenceType
  start_date?: string
  end_date?: string
  personnel_id?: number
}

export async function listAbsences(params: AbsenceListParams = {}): Promise<Absence[]> {
  const { data } = await api.get<Absence[]>('/api/absences', { params })
  return data
}

export async function listForPerson(personnelId: number): Promise<Absence[]> {
  const { data } = await api.get<Absence[]>(`/api/personnel/${personnelId}/absences`)
  return data
}

export async function createAbsence(personnelId: number, payload: Partial<Absence>): Promise<Absence> {
  const { data } = await api.post<Absence>(`/api/personnel/${personnelId}/absences`, payload)
  return data
}

export async function deleteAbsence(personnelId: number, absenceId: number): Promise<void> {
  await api.delete(`/api/personnel/${personnelId}/absences/${absenceId}`)
}
