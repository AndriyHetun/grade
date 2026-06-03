import { useState } from 'react'
import { useNavigate, Navigate } from 'react-router-dom'
import { login, changePassword } from '@/api/auth.api'
import { useAuthStore } from '@/store/auth.store'
import Logo from '@/components/layout/Logo'

export default function LoginPage() {
  const nav = useNavigate()
  const { token, setAuth } = useAuthStore()
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [err, setErr] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)

  // Force-change-password state.
  const [mustChange, setMustChange] = useState(false)
  const [pendingAuth, setPendingAuth] = useState<{
    token: string; userId: number; fullName: string; role: any; unitId: number | null
  } | null>(null)
  const [newPw, setNewPw] = useState('')
  const [newPw2, setNewPw2] = useState('')

  if (token) return <Navigate to="/home" replace />

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault()
    setErr(null)
    setLoading(true)
    try {
      const res = await login(username, password)
      const auth = {
        token: res.access_token,
        userId: res.user_id,
        fullName: res.full_name,
        role: res.role,
        unitId: res.unit_id,
      }
      if (res.password_expired) {
        // Save token temporarily so change-password API call passes auth header.
        setAuth(auth)
        setPendingAuth(auth)
        setMustChange(true)
        return
      }
      setAuth(auth)
      if (res.password_days_left <= 5 && res.password_days_left > 0) {
        alert(`Увага: ваш пароль необхідно змінити через ${res.password_days_left} дн.`)
      }
      nav('/home')
    } catch (e: any) {
      setErr(e?.response?.data?.detail ?? 'Помилка авторизації')
    } finally {
      setLoading(false)
    }
  }

  async function onChange(e: React.FormEvent) {
    e.preventDefault()
    setErr(null)
    if (newPw.length < 6) { setErr('Пароль має містити щонайменше 6 символів'); return }
    if (newPw !== newPw2) { setErr('Паролі не співпадають'); return }
    setLoading(true)
    try {
      await changePassword(password, newPw)
      // Re-login with new password — refresh expiry timestamp on server side already done.
      const res = await login(username, newPw)
      setAuth({
        token: res.access_token,
        userId: res.user_id,
        fullName: res.full_name,
        role: res.role,
        unitId: res.unit_id,
      })
      nav('/home')
    } catch (e: any) {
      setErr(e?.response?.data?.detail ?? 'Не вдалося змінити пароль')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-mundir-dark p-4">
      <div className="card w-full max-w-md">
        <div className="text-center mb-6">
          <div className="flex justify-center mb-3">
            <Logo size={72} />
          </div>
          <h1 className="text-3xl font-bold tracking-wider text-textp">KADRY</h1>
          <p className="text-textm text-sm mt-1">
            Програмний модуль обліку та контролю кадрових ресурсів
          </p>
          <p className="text-textm text-xs">ВІТІ ім. Героїв Крут</p>
        </div>

        {!mustChange ? (
          <form onSubmit={onSubmit}>
            <div className="space-y-4">
              <div>
                <label className="label">Логін</label>
                <input
                  className="input"
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  autoFocus
                />
              </div>
              <div>
                <label className="label">Пароль</label>
                <input
                  className="input"
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                />
              </div>
            </div>

            {err && <div className="mt-3 text-sm text-[#E53935]">{err}</div>}

            <button type="submit" className="btn-primary w-full mt-5" disabled={loading}>
              {loading ? 'Вхід...' : 'Увійти'}
            </button>

            <div className="mt-6 text-xs text-textm border-t border-bordr pt-3 space-y-1">
              <div>
                Тестові акаунти: <code>admin/admin123</code>, <code>hr/hr123</code>,{' '}
                <code>commander/cmd123</code>, <code>general/cmd123</code>, <code>viewer/view123</code>
              </div>
              <div>
                Начальники підрозділів: <code>faculty_ft</code>, <code>faculty_fit</code>,{' '}
                <code>faculty_fbz</code>, <code>faculty_fez</code>, <code>department_kaf11</code>,{' '}
                <code>course_ft_1k</code>, <code>group_ft11</code>. Пароль: <code>cmd123</code>.
              </div>
            </div>
          </form>
        ) : (
          <form onSubmit={onChange}>
            <div className="mb-4 text-sm text-[#F39200]">
              Термін дії пароля сплинув. Створіть новий пароль для продовження роботи.
            </div>
            <div className="space-y-4">
              <div>
                <label className="label">Новий пароль</label>
                <input className="input" type="password" value={newPw} onChange={(e) => setNewPw(e.target.value)} autoFocus />
              </div>
              <div>
                <label className="label">Повторіть пароль</label>
                <input className="input" type="password" value={newPw2} onChange={(e) => setNewPw2(e.target.value)} />
              </div>
            </div>

            {err && <div className="mt-3 text-sm text-[#E53935]">{err}</div>}

            <button type="submit" className="btn-primary w-full mt-5" disabled={loading}>
              {loading ? 'Збереження...' : 'Зберегти новий пароль'}
            </button>
          </form>
        )}
      </div>
    </div>
  )
}
