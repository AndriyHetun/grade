import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { useDashboard } from '@/hooks/useDashboard'
import { useAuthStore } from '@/store/auth.store'
import { ROLE_LABELS, STATUS_LABELS, type PersonnelStatus, type UserRole } from '@/types'

const STATUS_COLORS: Record<PersonnelStatus, string> = {
  ACTIVE:    '#4CAF50',
  ON_LEAVE:  '#F39200',
  DETACHED:  '#6B9FD4',
  SICK:      '#E53935',
}

// Section visibility per role.
const SECTIONS: Record<UserRole, {
  summary: boolean;
  staffing: boolean;
  byStatus: boolean;
  byRank: boolean;
  warnings: boolean;
  recent: boolean;
}> = {
  ADMIN:      { summary: true,  staffing: true,  byStatus: true,  byRank: true,  warnings: true,  recent: true  },
  HR_OFFICER: { summary: true,  staffing: true,  byStatus: true,  byRank: true,  warnings: true,  recent: true  },
  COMMANDER:  { summary: true,  staffing: true,  byStatus: true,  byRank: false, warnings: false, recent: true  },
  VIEWER:     { summary: true,  staffing: true,  byStatus: true,  byRank: true,  warnings: false, recent: false },
}

function StatCard({ title, value, accent }: { title: string; value: string | number; accent?: string }) {
  return (
    <div className="card">
      <div className="text-textm text-sm">{title}</div>
      <div className="text-3xl font-bold mt-2" style={{ color: accent ?? '#F5F0E8' }}>{value}</div>
    </div>
  )
}

export default function DashboardPage() {
  const { data, isLoading } = useDashboard()
  const { role } = useAuthStore()
  const cfg = (role && SECTIONS[role]) || SECTIONS.VIEWER

  if (isLoading || !data) {
    return <div className="text-textm">Завантаження...</div>
  }

  const statusData = Object.entries(data.by_status)
    .filter(([, v]) => v > 0)
    .map(([k, v]) => ({
      name: STATUS_LABELS[k as PersonnelStatus],
      value: v,
      color: STATUS_COLORS[k as PersonnelStatus],
    }))

  // Курси й групи захаращують вісь X (їх десятки) і вже агреговані у
  // кафедрах/факультетах. Показуємо лише значущі рівні; якщо для поточної
  // області доступу таких немає (напр. начальник курсу) — показуємо все.
  const significant = data.units_staffing.filter(
    (u) => u.unit_type !== 'COURSE' && u.unit_type !== 'GROUP',
  )
  const staffingData = (significant.length ? significant : data.units_staffing).map((u) => ({
    name: u.unit_name,
    Штат: u.staff_count,
    Факт: u.actual_count,
  }))

  const rankData = Object.entries(data.by_rank)
    .filter(([, v]) => v > 0)
    .map(([k, v]) => ({ name: k, value: v }))
    .sort((a, b) => b.value - a.value)
    .slice(0, 12)

  const onLeaveTotal =
    (data.by_status.ON_LEAVE ?? 0) +
    (data.by_status.DETACHED ?? 0) +
    (data.by_status.SICK ?? 0)

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-end flex-wrap gap-2">
        <h1 className="text-2xl font-bold">Дашборд</h1>
        <div className="text-sm text-textm">
          Подання для ролі: <span className="text-gold font-semibold">{role && ROLE_LABELS[role]}</span>
        </div>
      </div>

      {cfg.summary && (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <StatCard title="Всього осіб" value={data.total_personnel} accent="#F39200" />
          <StatCard title="В наявності" value={data.by_status.ACTIVE ?? 0} accent="#4CAF50" />
          <StatCard title="Відсутніх" value={onLeaveTotal} accent="#6B9FD4" />
          {role === 'HR_OFFICER' || role === 'ADMIN' ? (
            <StatCard title="Контракти що закінчуються" value={data.contracts_expiring} accent="#E53935" />
          ) : (
            <StatCard title="Укомплектованість" value={`${data.staffing_percent}%`} accent="#F5C447" />
          )}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {cfg.staffing && (
          <div className="card">
            <h3 className="text-lg font-semibold mb-3">Укомплектованість підрозділів</h3>
            <div style={{ width: '100%', height: 320 }}>
              <ResponsiveContainer>
                <BarChart data={staffingData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#3d3a2a" />
                  <XAxis dataKey="name" stroke="#A89F8C" tick={{ fontSize: 11 }} interval={0} angle={-45} textAnchor="end" height={90} />
                  <YAxis stroke="#A89F8C" />
                  <Tooltip contentStyle={{ background: '#2a2718', border: '1px solid #3d3a2a' }} />
                  <Legend />
                  <Bar dataKey="Штат" fill="#707276" />
                  <Bar dataKey="Факт" fill="#F39200" />
                </BarChart>
              </ResponsiveContainer>
            </div>
            <div className="mt-3 text-sm text-textm">
              Загальна укомплектованість: <span className="text-gold font-bold">{data.staffing_percent}%</span>
            </div>
          </div>
        )}

        {cfg.byStatus && (
          <div className="card">
            <h3 className="text-lg font-semibold mb-3">Розподіл за статусами</h3>
            <div style={{ width: '100%', height: 320 }}>
              <ResponsiveContainer>
                <PieChart>
                  <Pie data={statusData} dataKey="value" nameKey="name" outerRadius={110} label>
                    {statusData.map((d) => <Cell key={d.name} fill={d.color} />)}
                  </Pie>
                  <Tooltip contentStyle={{ background: '#2a2718', border: '1px solid #3d3a2a' }} />
                  <Legend />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </div>
        )}
      </div>

      {cfg.byRank && rankData.length > 0 && (
        <div className="card">
          <h3 className="text-lg font-semibold mb-3">Розподіл за званнями</h3>
          <div style={{ width: '100%', height: 280 }}>
            <ResponsiveContainer>
              <BarChart data={rankData} layout="vertical">
                <CartesianGrid strokeDasharray="3 3" stroke="#3d3a2a" />
                <XAxis type="number" stroke="#A89F8C" />
                <YAxis dataKey="name" type="category" stroke="#A89F8C" width={140} tick={{ fontSize: 11 }} />
                <Tooltip contentStyle={{ background: '#2a2718', border: '1px solid #3d3a2a' }} />
                <Bar dataKey="value" fill="#F5C447" name="Осіб" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      {cfg.warnings && (data.contracts_expiring > 0 || data.clearance_expiring > 0) && (
        <div className="card border-l-4" style={{ borderLeftColor: '#E53935' }}>
          <h3 className="text-lg font-semibold mb-2 text-[#E53935]">Попередження</h3>
          <ul className="space-y-1 text-textp">
            {data.contracts_expiring > 0 && (
              <li>• Контрактів що закінчуються найближчі 30 днів: <b>{data.contracts_expiring}</b></li>
            )}
            {data.clearance_expiring > 0 && (
              <li>• Допусків що закінчуються найближчі 30 днів: <b>{data.clearance_expiring}</b></li>
            )}
          </ul>
        </div>
      )}

      {cfg.recent && data.recent_events.length > 0 && (
        <div className="card">
          <h3 className="text-lg font-semibold mb-3">Останні кадрові події</h3>
          <ul className="divide-y divide-bordr">
            {data.recent_events.map((e) => (
              <li key={e.id} className="py-2 flex justify-between text-sm">
                <div>
                  <div className="font-semibold">{e.personnel_name}</div>
                  <div className="text-textm">{e.description}</div>
                </div>
                <div className="text-textm">{new Date(e.event_date).toLocaleDateString('uk-UA')}</div>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  )
}
