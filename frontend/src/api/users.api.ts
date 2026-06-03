import { api } from './axios'
import type { User, UserRole } from '@/types'

export interface UserCreatePayload {
  username: string
  password: string
  full_name: string
  role: UserRole
  unit_id?: number | null
  active?: boolean
}

export interface UserUpdatePayload {
  full_name?: string
  role?: UserRole
  unit_id?: number | null
  active?: boolean
  password?: string
}

export async function listUsers(): Promise<User[]> {
  const { data } = await api.get<User[]>('/api/users')
  return data
}

export async function createUser(payload: UserCreatePayload): Promise<User> {
  const { data } = await api.post<User>('/api/users', payload)
  return data
}

export async function updateUser(id: number, payload: UserUpdatePayload): Promise<User> {
  const { data } = await api.put<User>(`/api/users/${id}`, payload)
  return data
}

export async function deleteUser(id: number): Promise<void> {
  await api.delete(`/api/users/${id}`)
}
