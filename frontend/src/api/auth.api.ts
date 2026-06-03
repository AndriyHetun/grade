import { api } from './axios'
import type { AuthResponse } from '@/types'

export async function login(username: string, password: string): Promise<AuthResponse> {
  const { data } = await api.post<AuthResponse>('/api/auth/login', { username, password })
  return data
}

export async function changePassword(old_password: string, new_password: string): Promise<void> {
  await api.post('/api/auth/change-password', { old_password, new_password })
}
