import { api } from './axios'
import type {
  Contract,
  DocumentItem,
  Personnel,
  PersonnelCategory,
  PersonnelDetail,
  PersonnelEvent,
  PersonnelPage,
  PersonnelStatus,
} from '@/types'

export type PersonnelSortField =
  | 'last_name' | 'rank' | 'status' | 'category' | 'unit' | 'contract_end' | 'clearance'

export interface PersonnelListParams {
  unit_id?: number
  status?: PersonnelStatus
  category?: PersonnelCategory
  rank?: string
  clearance_level?: string
  contract_days?: number
  search?: string
  sort_by?: PersonnelSortField
  sort_dir?: 'asc' | 'desc'
  page?: number
  size?: number
}

export async function listPersonnel(params: PersonnelListParams = {}): Promise<PersonnelPage> {
  const { data } = await api.get<PersonnelPage>('/api/personnel', { params })
  return data
}

export async function getPersonnel(id: number): Promise<PersonnelDetail> {
  const { data } = await api.get<PersonnelDetail>(`/api/personnel/${id}`)
  return data
}

export async function createPersonnel(payload: Partial<PersonnelDetail>): Promise<PersonnelDetail> {
  const { data } = await api.post<PersonnelDetail>('/api/personnel', payload)
  return data
}

export async function updatePersonnel(id: number, payload: Partial<PersonnelDetail>): Promise<PersonnelDetail> {
  const { data } = await api.put<PersonnelDetail>(`/api/personnel/${id}`, payload)
  return data
}

export async function deletePersonnel(id: number): Promise<void> {
  await api.delete(`/api/personnel/${id}`)
}

export async function patchStatus(id: number, status: PersonnelStatus): Promise<Personnel> {
  const { data } = await api.patch<Personnel>(`/api/personnel/${id}/status`, { status })
  return data
}

export async function listEvents(personnelId: number): Promise<PersonnelEvent[]> {
  const { data } = await api.get<PersonnelEvent[]>(`/api/personnel/${personnelId}/events`)
  return data
}

export async function listDocuments(personnelId: number): Promise<DocumentItem[]> {
  const { data } = await api.get<DocumentItem[]>(`/api/personnel/${personnelId}/documents`)
  return data
}

export async function uploadDocument(personnelId: number, file: File, title: string): Promise<DocumentItem> {
  const fd = new FormData()
  fd.append('file', file)
  fd.append('title', title)
  const { data } = await api.post<DocumentItem>(
    `/api/personnel/${personnelId}/documents`,
    fd,
    { headers: { 'Content-Type': 'multipart/form-data' } },
  )
  return data
}

export async function deleteDocument(personnelId: number, documentId: number): Promise<void> {
  await api.delete(`/api/personnel/${personnelId}/documents/${documentId}`)
}

export function documentDownloadUrl(personnelId: number, documentId: number): string {
  return `/api/personnel/${personnelId}/documents/${documentId}/download`
}

export async function listContracts(personnelId: number): Promise<Contract[]> {
  const { data } = await api.get<Contract[]>(`/api/personnel/${personnelId}/contracts`)
  return data
}

export async function createContract(personnelId: number, payload: Partial<Contract>): Promise<Contract> {
  const { data } = await api.post<Contract>(`/api/personnel/${personnelId}/contracts`, payload)
  return data
}
