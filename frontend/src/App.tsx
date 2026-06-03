import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import AppLayout from '@/components/layout/AppLayout'
import ProtectedRoute from '@/components/common/ProtectedRoute'
import LoginPage from '@/pages/LoginPage'
import HomePage from '@/pages/HomePage'
import DashboardPage from '@/pages/DashboardPage'
import UnitsPage from '@/pages/UnitsPage'
import PersonnelPage from '@/pages/PersonnelPage'
import PersonnelCardPage from '@/pages/PersonnelCardPage'
import AbsencesPage from '@/pages/AbsencesPage'
import ReportsPage from '@/pages/ReportsPage'
import UsersPage from '@/pages/UsersPage'

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      refetchOnWindowFocus: false,
      staleTime: 30_000,
    },
  },
})

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route element={<ProtectedRoute><AppLayout /></ProtectedRoute>}>
            <Route path="/" element={<Navigate to="/home" replace />} />
            <Route path="/home" element={<HomePage />} />
            <Route path="/dashboard" element={<DashboardPage />} />
            {/* Units management — accessible only from Personnel or Users page, not in sidebar */}
            <Route path="/units" element={
              <ProtectedRoute roles={['ADMIN', 'HR_OFFICER', 'VIEWER']}><UnitsPage /></ProtectedRoute>
            } />
            <Route path="/personnel" element={<PersonnelPage />} />
            <Route path="/personnel/new" element={
              <ProtectedRoute roles={['ADMIN', 'HR_OFFICER', 'COMMANDER']}><PersonnelCardPage /></ProtectedRoute>
            } />
            <Route path="/personnel/:id" element={<PersonnelCardPage />} />
            <Route path="/absences" element={<AbsencesPage />} />
            <Route path="/reports" element={
              <ProtectedRoute roles={['ADMIN', 'HR_OFFICER', 'COMMANDER', 'VIEWER']}><ReportsPage /></ProtectedRoute>
            } />
            <Route path="/users" element={
              <ProtectedRoute roles={['ADMIN']}><UsersPage /></ProtectedRoute>
            } />
          </Route>
          <Route path="*" element={<Navigate to="/home" replace />} />
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  )
}
