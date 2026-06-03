import { Link } from 'react-router-dom'
import { useDashboard } from '@/hooks/useDashboard'
import { useUnitsFlat } from '@/hooks/useUnits'
import { useAuthStore } from '@/store/auth.store'
import { ROLE_LABELS, STATUS_LABELS, type Unit } from '@/types'
import Logo from '@/components/layout/Logo'

const QUICK_LINKS = [
  { to: '/personnel',  title: 'Особовий склад',  hint: 'Картки осіб, картка кадрової служби',  icon: '◉', roles: ['ADMIN', 'HR_OFFICER', 'COMMANDER', 'VIEWER'] },
  { to: '/absences',   title: 'Відсутності',     hint: 'Відпустки, відрядження, лікарняні',   icon: '▤', roles: ['ADMIN', 'HR_OFFICER', 'COMMANDER', 'VIEWER'] },
  { to: '/reports',    title: 'Звіти',           hint: 'Стройова записка, штатно-посадовий', icon: '▢', roles: ['ADMIN', 'HR_OFFICER', 'COMMANDER', 'VIEWER'] },
  { to: '/dashboard',  title: 'Дашборд',         hint: 'Графіки, статистика, попередження',  icon: '◆', roles: ['ADMIN', 'HR_OFFICER', 'COMMANDER', 'VIEWER'] },
  { to: '/users',      title: 'Користувачі',     hint: 'Керування доступом',                  icon: '◌', roles: ['ADMIN'] },
]

export default function HomePage() {
  const { role, unitId } = useAuthStore()
  const { data } = useDashboard()
  const { data: units } = useUnitsFlat()

  const today = new Date()
  const dateStr = today.toLocaleDateString('uk-UA', {
    day: 'numeric', month: 'long', year: 'numeric',
  })
  const hour = today.getHours()
  const greet =
    hour < 5  ? 'Доброї ночі' :
    hour < 12 ? 'Доброго ранку' :
    hour < 17 ? 'Доброго дня' :
    hour < 22 ? 'Доброго вечора' : 'Доброї ночі'

  const links = QUICK_LINKS.filter((l) => role && l.roles.includes(role))
  const visibleUnits = units ?? []
  const ownUnit = visibleUnits.find((u) => u.id === unitId)
  const commandCards = role === 'COMMANDER' && ownUnit
    ? getCommandCards(ownUnit, visibleUnits)
    : []

  const active   = data?.by_status.ACTIVE ?? 0
  const onLeave  = data?.by_status.ON_LEAVE ?? 0
  const detached = data?.by_status.DETACHED ?? 0
  const sick     = data?.by_status.SICK ?? 0

  return (
    <div className="space-y-6">
      {/* Hero */}
      <div className="rounded-md overflow-hidden border border-bordr"
           style={{
             background: 'linear-gradient(135deg, #2a2718 0%, #3d3a2a 60%, #4a3f1f 100%)',
           }}>
        <div className="p-8 flex flex-col md:flex-row gap-6 items-center md:items-start">
          <Logo size={96} />
          <div className="flex-1 text-center md:text-left">
            <div className="text-textm text-sm">{dateStr}</div>
            <h1 className="text-3xl md:text-4xl font-bold text-textp mt-1">
              {greet}!
            </h1>
            <p className="text-textm mt-2">
              {role && ROLE_LABELS[role]} · ВВНЗ «ВІТІ імені Героїв Крут»
            </p>
            <p className="text-textm text-sm mt-3 max-w-2xl">
              Програмний модуль автоматизованого обліку та контролю кадрових ресурсів.
              Швидкий доступ до особового складу, відсутностей, звітів та аналітики.
            </p>
          </div>
        </div>
      </div>

      {/* Stat summary */}
      {data && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
          <SummaryCard label="Всього осіб"     value={data.total_personnel} color="#F39200" />
          <SummaryCard label={STATUS_LABELS.ACTIVE}    value={active}    color="#4CAF50" />
          <SummaryCard label="Відсутні"         value={onLeave + detached + sick} color="#6B9FD4" />
          <SummaryCard label="Контракти ⌐30д"   value={data.contracts_expiring} color="#E53935" />
        </div>
      )}

      {/* Quick links */}
      <div>
        <h2 className="text-xl font-bold mb-3">Швидкі дії</h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
          {links.map((l) => (
            <Link
              key={l.to}
              to={l.to}
              className="card hover:border-gold transition-colors flex items-start gap-3"
            >
              <div className="w-10 h-10 rounded-sm bg-gold/15 text-gold flex items-center justify-center text-xl shrink-0">
                {l.icon}
              </div>
              <div>
                <div className="font-semibold text-textp">{l.title}</div>
                <div className="text-textm text-sm">{l.hint}</div>
              </div>
            </Link>
          ))}
        </div>
      </div>

      {role === 'COMMANDER' && ownUnit && (
        <div>
          <div className="flex flex-wrap items-end justify-between gap-3 mb-3">
            <div>
              <h2 className="text-xl font-bold">{ownUnit.name}</h2>
              <p className="text-textm text-sm">
                Оберіть підрозділ, щоб сформувати звіт або перейти до його особового складу.
              </p>
            </div>
            <Link to={`/reports?unit_id=${ownUnit.id}`} className="btn-secondary">
              Звіт по всьому доступу
            </Link>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-3">
            {(commandCards.length ? commandCards : [ownUnit]).map((u) => {
              const children = getDisplayChildren(u, visibleUnits)
              return (
                <Link
                  key={u.id}
                  to={`/reports?unit_id=${u.id}`}
                  className="card hover:border-gold transition-colors"
                >
                  <div className="flex items-center gap-3">
                    <div className="w-10 h-10 rounded-sm bg-gold/15 text-gold flex items-center justify-center text-xl shrink-0">▦</div>
                    <div>
                      <div className="font-semibold text-textp">{u.short_name || u.name}</div>
                      <div className="text-textm text-sm">{unitTypeLabel(u)}</div>
                    </div>
                  </div>
                  {children.length > 0 && (
                    <div className="mt-3 flex flex-wrap gap-1">
                      {children.slice(0, 6).map((child) => (
                        <span key={child.id} className="text-xs border border-bordr rounded-sm px-2 py-1 text-textm">
                          {child.short_name || child.name}
                        </span>
                      ))}
                      {children.length > 6 && (
                        <span className="text-xs border border-bordr rounded-sm px-2 py-1 text-textm">
                          +{children.length - 6}
                        </span>
                      )}
                    </div>
                  )}
                </Link>
              )
            })}
          </div>
        </div>
      )}
    </div>
  )
}

function getCommandCards(ownUnit: Unit, units: Unit[]): Unit[] {
  const children = units.filter((u) => u.parent_id === ownUnit.id)
  if (ownUnit.unit_type === 'INSTITUTE') {
    return children.filter((u) => u.unit_type === 'FACULTY')
  }
  if (ownUnit.unit_type === 'FACULTY') {
    return children.filter((u) => u.unit_type === 'DEPARTMENT' || u.unit_type === 'COURSE')
  }
  if (ownUnit.unit_type === 'COURSE') {
    return children.filter((u) => u.unit_type === 'GROUP')
  }
  return children
}

function getDisplayChildren(unit: Unit, units: Unit[]): Unit[] {
  const children = units.filter((u) => u.parent_id === unit.id)
  if (unit.unit_type === 'FACULTY') {
    const departments = children.filter((u) => u.unit_type === 'DEPARTMENT')
    return departments.length ? departments : children
  }
  return children
}

function unitTypeLabel(unit: Unit): string {
  switch (unit.unit_type) {
    case 'FACULTY': return 'Факультет: кафедри та курси'
    case 'DEPARTMENT': return 'Кафедра: сформувати звіт'
    case 'COURSE': return 'Курс: групи та курсанти'
    case 'GROUP': return 'Група: сформувати звіт'
    case 'BATTALION': return 'Батальйон: сформувати звіт'
    case 'COMMAND': return 'Командування: сформувати звіт'
    default: return 'Підрозділ: сформувати звіт'
  }
}

function SummaryCard({ label, value, color }: { label: string; value: number; color: string }) {
  return (
    <div className="card">
      <div className="text-textm text-xs uppercase tracking-wide">{label}</div>
      <div className="text-2xl md:text-3xl font-bold mt-1" style={{ color }}>{value}</div>
    </div>
  )
}
