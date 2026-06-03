import { useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { useUnitsFlat } from '@/hooks/useUnits'
import {
  useDownloadContractsExpiring,
  useDownloadLeaveSchedule,
  useDownloadPersonnelList,
  useDownloadStaffing,
  useDownloadStroyovaZapyska,
  useDownloadVacancies,
} from '@/hooks/useReports'
import {
  CATEGORY_LABELS, STATUS_OPTIONS,
  type PersonnelCategory, type PersonnelStatus, type Unit,
} from '@/types'
import type { ReportFormat } from '@/api/reports.api'

type ReportTab =
  | 'staff_list'
  | 'stroyova'
  | 'leave_schedule'
  | 'vacancies'
  | 'contracts'
  | 'staffing'

const TABS: { id: ReportTab; label: string; hint: string }[] = [
  { id: 'staff_list',     label: 'Штатно-посадовий облік',   hint: 'Список особового складу з ВОС, ШПК, посадою. Окремо для постійного складу або курсантів.' },
  { id: 'stroyova',       label: 'Стройова записка',         hint: 'Укомплектованість за статусами по підрозділах' },
  { id: 'leave_schedule', label: 'Графік відпусток',         hint: 'Зведений графік відпусток за рік (обидві гілки або окремо)' },
  { id: 'vacancies',      label: 'Вакантні посади',          hint: 'Журнал вакансій штатно-посадової книги' },
  { id: 'contracts',      label: 'Контракти що закінчуються', hint: 'Список осіб з контрактом, що добігає кінця' },
  { id: 'staffing',       label: 'Укомплектованість',         hint: 'Зведений штат: постійний склад / курсанти / разом' },
]

export default function ReportsPage() {
  const [tab, setTab] = useState<ReportTab>('staff_list')
  const [searchParams] = useSearchParams()
  const initialUnitId = searchParams.get('unit_id')
  const parsedUnitId = initialUnitId ? Number(initialUnitId) : NaN
  const selectedUnitId = Number.isInteger(parsedUnitId) && parsedUnitId > 0 ? parsedUnitId : ''
  const { data: units } = useUnitsFlat()

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Звіти</h1>

      <div className="card">
        <div className="flex flex-wrap gap-1 -mx-2 -mt-2 mb-3 border-b border-bordr">
          {TABS.map((t) => (
            <button
              key={t.id}
              onClick={() => setTab(t.id)}
              className={`px-3 py-2 text-sm font-semibold rounded-t-sm transition-colors ${
                tab === t.id ? 'bg-gold text-mundir-dark' : 'text-textp hover:bg-mundir-light'
              }`}
            >
              {t.label}
            </button>
          ))}
        </div>
        <p className="text-textm text-sm">{TABS.find((t) => t.id === tab)?.hint}</p>
      </div>

      {tab === 'staff_list'     && <StaffListReport units={units ?? []} initialUnitId={selectedUnitId} />}
      {tab === 'stroyova'       && <StroyovaReport units={units ?? []} initialUnitId={selectedUnitId} />}
      {tab === 'leave_schedule' && <LeaveScheduleReport units={units ?? []} initialUnitId={selectedUnitId} />}
      {tab === 'vacancies'      && <VacanciesReport units={units ?? []} initialUnitId={selectedUnitId} />}
      {tab === 'contracts'      && <ContractsExpiringReport units={units ?? []} initialUnitId={selectedUnitId} />}
      {tab === 'staffing'       && <StaffingReport units={units ?? []} initialUnitId={selectedUnitId} />}
    </div>
  )
}

function FormatPicker({ value, onChange }: { value: ReportFormat; onChange: (f: ReportFormat) => void }) {
  return (
    <div>
      <label className="label">Формат</label>
      <select className="input" value={value} onChange={(e) => onChange(e.target.value as ReportFormat)}>
        <option value="pdf">PDF</option>
        <option value="excel">Excel</option>
      </select>
    </div>
  )
}

function CategoryPicker({
  value, onChange, label = 'Категорія',
}: {
  value: PersonnelCategory | ''; onChange: (v: PersonnelCategory | '') => void; label?: string;
}) {
  return (
    <div>
      <label className="label">{label}</label>
      <select className="input" value={value} onChange={(e) => onChange((e.target.value || '') as any)}>
        <option value="">Усі (обидві гілки)</option>
        <option value="PERMANENT">{CATEGORY_LABELS.PERMANENT}</option>
        <option value="CADET">{CATEGORY_LABELS.CADET}</option>
      </select>
    </div>
  )
}

function UnitPicker({
  units, value, onChange, label = 'Підрозділ', allowAll = true,
}: {
  units: Unit[]; value: number | ''; onChange: (v: number | '') => void;
  label?: string; allowAll?: boolean;
}) {
  const byId = new Map(units.map((u) => [u.id, u]))
  function depth(u: Unit): number {
    let d = 0; let cur: Unit | undefined = u
    while (cur && cur.parent_id != null) { cur = byId.get(cur.parent_id); d++ }
    return d
  }
  const sorted = [...units].sort((a, b) => {
    const da = depth(a), db = depth(b)
    if (da !== db) return da - db
    return a.name.localeCompare(b.name)
  })
  return (
    <div>
      <label className="label">{label}</label>
      <select className="input" value={value} onChange={(e) => onChange(e.target.value ? Number(e.target.value) : '')}>
        {allowAll && <option value="">Усі (інститут)</option>}
        {sorted.map((u) => (
          <option key={u.id} value={u.id}>
            {'— '.repeat(depth(u))}{u.short_name || u.name}
          </option>
        ))}
      </select>
    </div>
  )
}

function StaffListReport({ units, initialUnitId }: { units: Unit[]; initialUnitId: number | '' }) {
  const [unitId, setUnitId] = useState<number | ''>(initialUnitId)
  const [status, setStatus] = useState<PersonnelStatus | ''>('')
  const [category, setCategory] = useState<PersonnelCategory | ''>('')
  const [fmt, setFmt] = useState<ReportFormat>('pdf')
  const m = useDownloadPersonnelList()

  return (
    <div className="card">
      <h3 className="text-lg font-semibold mb-3">Штатно-посадовий облік особового складу</h3>
      <div className="grid grid-cols-1 md:grid-cols-5 gap-3">
        <UnitPicker units={units} value={unitId} onChange={setUnitId} />
        <CategoryPicker value={category} onChange={setCategory} />
        <div>
          <label className="label">Статус</label>
          <select className="input" value={status} onChange={(e) => setStatus((e.target.value || '') as any)}>
            <option value="">Усі</option>
            {STATUS_OPTIONS.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
          </select>
        </div>
        <FormatPicker value={fmt} onChange={setFmt} />
        <div className="flex items-end">
          <button
            className="btn-primary w-full"
            disabled={m.isPending}
            onClick={() => m.mutate({
              unit_id: unitId === '' ? undefined : unitId,
              status: status || undefined,
              category: category || undefined,
              format: fmt,
            })}
          >
            {m.isPending ? 'Формується...' : 'Сформувати'}
          </button>
        </div>
      </div>
    </div>
  )
}

function StroyovaReport({ units, initialUnitId }: { units: Unit[]; initialUnitId: number | '' }) {
  const [unitId, setUnitId] = useState<number | ''>(initialUnitId)
  const [fmt, setFmt] = useState<ReportFormat>('pdf')
  const m = useDownloadStroyovaZapyska()
  return (
    <div className="card">
      <h3 className="text-lg font-semibold mb-3">Стройова записка</h3>
      <p className="text-textm text-sm mb-3">
        Деталізована за статусами (в наявності, відпустка, відрядження, хворі, вакантні)
        для кожного підпорядкованого підрозділу.
      </p>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
        <UnitPicker units={units} value={unitId} onChange={setUnitId} label="Рівень формування" />
        <FormatPicker value={fmt} onChange={setFmt} />
        <div className="flex items-end">
          <button className="btn-primary w-full" disabled={m.isPending}
            onClick={() => m.mutate({ unit_id: unitId === '' ? undefined : unitId, format: fmt })}>
            {m.isPending ? 'Формується...' : 'Сформувати'}
          </button>
        </div>
      </div>
    </div>
  )
}

function LeaveScheduleReport({ units, initialUnitId }: { units: Unit[]; initialUnitId: number | '' }) {
  const currentYear = new Date().getFullYear()
  const [year, setYear] = useState(currentYear)
  const [unitId, setUnitId] = useState<number | ''>(initialUnitId)
  const [category, setCategory] = useState<PersonnelCategory | ''>('')
  const [fmt, setFmt] = useState<ReportFormat>('pdf')
  const m = useDownloadLeaveSchedule()
  return (
    <div className="card">
      <h3 className="text-lg font-semibold mb-3">Звід графіка відпусток</h3>
      <div className="grid grid-cols-1 md:grid-cols-5 gap-3">
        <div>
          <label className="label">Рік</label>
          <input className="input" type="number" min={2000} max={2100} value={year}
            onChange={(e) => setYear(Number(e.target.value))} />
        </div>
        <UnitPicker units={units} value={unitId} onChange={setUnitId} />
        <CategoryPicker value={category} onChange={setCategory} />
        <FormatPicker value={fmt} onChange={setFmt} />
        <div className="flex items-end">
          <button className="btn-primary w-full" disabled={m.isPending}
            onClick={() => m.mutate({
              year, unit_id: unitId === '' ? undefined : unitId,
              category: category || undefined, format: fmt,
            })}>
            {m.isPending ? 'Формується...' : 'Сформувати'}
          </button>
        </div>
      </div>
    </div>
  )
}

function VacanciesReport({ units, initialUnitId }: { units: Unit[]; initialUnitId: number | '' }) {
  const [unitId, setUnitId] = useState<number | ''>(initialUnitId)
  const [fmt, setFmt] = useState<ReportFormat>('pdf')
  const m = useDownloadVacancies()
  return (
    <div className="card">
      <h3 className="text-lg font-semibold mb-3">Журнал вакантних посад</h3>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
        <UnitPicker units={units} value={unitId} onChange={setUnitId} />
        <FormatPicker value={fmt} onChange={setFmt} />
        <div className="flex items-end">
          <button className="btn-primary w-full" disabled={m.isPending}
            onClick={() => m.mutate({ unit_id: unitId === '' ? undefined : unitId, format: fmt })}>
            {m.isPending ? 'Формується...' : 'Сформувати'}
          </button>
        </div>
      </div>
    </div>
  )
}

function ContractsExpiringReport({ units, initialUnitId }: { units: Unit[]; initialUnitId: number | '' }) {
  const [days, setDays] = useState(30)
  const [unitId, setUnitId] = useState<number | ''>(initialUnitId)
  const [fmt, setFmt] = useState<ReportFormat>('pdf')
  const m = useDownloadContractsExpiring()
  return (
    <div className="card">
      <h3 className="text-lg font-semibold mb-3">Контракти що закінчуються</h3>
      <div className="grid grid-cols-1 md:grid-cols-4 gap-3">
        <div><label className="label">Днів наперед</label><input className="input" type="number" value={days} min={1} max={365} onChange={(e) => setDays(Number(e.target.value))} /></div>
        <UnitPicker units={units} value={unitId} onChange={setUnitId} />
        <FormatPicker value={fmt} onChange={setFmt} />
        <div className="flex items-end">
          <button className="btn-primary w-full" disabled={m.isPending}
            onClick={() => m.mutate({ days, unit_id: unitId === '' ? undefined : unitId, format: fmt })}>
            {m.isPending ? 'Формується...' : 'Сформувати'}
          </button>
        </div>
      </div>
    </div>
  )
}

function StaffingReport({ units, initialUnitId }: { units: Unit[]; initialUnitId: number | '' }) {
  const [unitId, setUnitId] = useState<number | ''>(initialUnitId)
  const [category, setCategory] = useState<PersonnelCategory | ''>('')
  const [fmt, setFmt] = useState<ReportFormat>('pdf')
  const m = useDownloadStaffing()
  return (
    <div className="card">
      <h3 className="text-lg font-semibold mb-3">Звіт укомплектованості (зведений)</h3>
      <div className="grid grid-cols-1 md:grid-cols-4 gap-3">
        <UnitPicker units={units} value={unitId} onChange={setUnitId} />
        <CategoryPicker value={category} onChange={setCategory} />
        <FormatPicker value={fmt} onChange={setFmt} />
        <div className="flex items-end">
          <button className="btn-primary w-full" disabled={m.isPending}
            onClick={() => m.mutate({ unit_id: unitId === '' ? undefined : unitId, category: category || undefined, format: fmt })}>
            {m.isPending ? 'Формується...' : 'Сформувати'}
          </button>
        </div>
      </div>
    </div>
  )
}
