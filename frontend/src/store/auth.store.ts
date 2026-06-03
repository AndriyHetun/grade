import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import type { UserRole } from '@/types'

export interface AuthState {
  token: string | null
  userId: number | null
  fullName: string | null
  role: UserRole | null
  unitId: number | null
  setAuth: (data: {
    token: string
    userId: number
    fullName: string
    role: UserRole
    unitId: number | null
  }) => void
  logout: () => void
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      token: null,
      userId: null,
      fullName: null,
      role: null,
      unitId: null,
      setAuth: ({ token, userId, fullName, role, unitId }) =>
        set({ token, userId, fullName, role, unitId }),
      logout: () =>
        set({ token: null, userId: null, fullName: null, role: null, unitId: null }),
    }),
    { name: 'kadry-auth' },
  ),
)
