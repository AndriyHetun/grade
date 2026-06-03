import { NavLink } from 'react-router-dom'
import { useAuthStore } from '@/store/auth.store'
import { ROLE_LABELS } from '@/types'
import Logo from './Logo'

const ALL_ITEMS = [
  { to: '/home',       label: 'Домашня',          icon: '⌂', roles: ['ADMIN', 'HR_OFFICER', 'COMMANDER', 'VIEWER'] },
  { to: '/dashboard',  label: 'Дашборд',          icon: '◆', roles: ['ADMIN', 'HR_OFFICER', 'COMMANDER', 'VIEWER'] },
  { to: '/personnel',  label: 'Особовий склад',   icon: '◉', roles: ['ADMIN', 'HR_OFFICER', 'COMMANDER', 'VIEWER'] },
  { to: '/absences',   label: 'Відсутності',      icon: '▤', roles: ['ADMIN', 'HR_OFFICER', 'COMMANDER', 'VIEWER'] },
  { to: '/reports',    label: 'Звіти',            icon: '▢', roles: ['ADMIN', 'HR_OFFICER', 'COMMANDER', 'VIEWER'] },
  { to: '/users',      label: 'Користувачі',      icon: '◌', roles: ['ADMIN'] },
]

export default function Sidebar() {
  const { fullName, role, logout } = useAuthStore()
  const items = ALL_ITEMS.filter((it) => role && it.roles.includes(role))

  return (
    <aside className="w-64 shrink-0 flex flex-col bg-mundir border-r border-bordr min-h-screen">
      <NavLink to="/home" className="block p-5 border-b border-mundir-light">
        <Logo size={40} withText />
      </NavLink>

      <nav className="flex-1 py-3">
        {items.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            className={({ isActive }) =>
              `flex items-center gap-3 px-5 py-3 transition-colors text-sm font-semibold ${
                isActive
                  ? 'bg-gold text-mundir-dark'
                  : 'text-textp hover:bg-mundir-light'
              }`
            }
          >
            <span className="text-lg w-5 text-center">{item.icon}</span>
            <span>{item.label}</span>
          </NavLink>
        ))}
      </nav>

      <div className="p-4 border-t border-mundir-light">
        <div className="text-sm font-semibold text-textp">{fullName}</div>
        <div className="text-xs text-textm">{role && ROLE_LABELS[role]}</div>
        <button
          onClick={logout}
          className="mt-3 w-full text-sm py-1.5 px-3 border border-bordr rounded-sm text-textp hover:bg-mundir-light"
        >
          Вийти
        </button>
      </div>
    </aside>
  )
}
