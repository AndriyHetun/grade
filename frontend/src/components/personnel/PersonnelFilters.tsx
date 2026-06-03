import type { PersonnelCategory, PersonnelStatus } from '@/types'
import { CATEGORY_LABELS, CLEARANCE_LEVELS, RANKS, STATUS_OPTIONS } from '@/types'
import { useUnitsFlat } from '@/hooks/useUnits'

export interface PersonnelFiltersValue {
  unit_id?: number
  status?: PersonnelStatus
  category?: PersonnelCategory
  rank?: string
  clearance_level?: string
  contract_days?: number
  search?: string
}

interface Props {
  value: PersonnelFiltersValue
  onChange: (next: PersonnelFiltersValue) => void
}

const CONTRACT_OPTIONS: { value: number; label: string }[] = [
  { value: 30,  label: 'Завершується ≤ 30 днів' },
  { value: 60,  label: 'Завершується ≤ 60 днів' },
  { value: 90,  label: 'Завершується ≤ 90 днів' },
]

export default function PersonnelFilters({ value, onChange }: Props) {
  const { data: units } = useUnitsFlat()
  const activeCount = Object.values(value).filter((v) => v !== undefined && v !== '').length

  return (
    <div className="card space-y-3">
      <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-4 gap-3">
        <div>
          <label className="label">Підрозділ</label>
          <select
            className="input"
            value={value.unit_id ?? ''}
            onChange={(e) =>
              onChange({ ...value, unit_id: e.target.value ? Number(e.target.value) : undefined })
            }
          >
            <option value="">Усі</option>
            {(units ?? []).map((u) => (
              <option key={u.id} value={u.id}>{u.name}</option>
            ))}
          </select>
        </div>
        <div>
          <label className="label">Категорія</label>
          <select
            className="input"
            value={value.category ?? ''}
            onChange={(e) => onChange({ ...value, category: (e.target.value || undefined) as PersonnelCategory | undefined })}
          >
            <option value="">Усі</option>
            <option value="PERMANENT">{CATEGORY_LABELS.PERMANENT}</option>
            <option value="CADET">{CATEGORY_LABELS.CADET}</option>
          </select>
        </div>
        <div>
          <label className="label">Статус</label>
          <select
            className="input"
            value={value.status ?? ''}
            onChange={(e) => onChange({ ...value, status: (e.target.value || undefined) as PersonnelStatus | undefined })}
          >
            <option value="">Усі</option>
            {STATUS_OPTIONS.map((o) => (
              <option key={o.value} value={o.value}>{o.label}</option>
            ))}
          </select>
        </div>
        <div>
          <label className="label">Звання</label>
          <select
            className="input"
            value={value.rank ?? ''}
            onChange={(e) => onChange({ ...value, rank: e.target.value || undefined })}
          >
            <option value="">Усі</option>
            {RANKS.map((r) => <option key={r} value={r}>{r}</option>)}
          </select>
        </div>
        <div>
          <label className="label">Рівень допуску</label>
          <select
            className="input"
            value={value.clearance_level ?? ''}
            onChange={(e) => onChange({ ...value, clearance_level: e.target.value || undefined })}
          >
            <option value="">Усі</option>
            {CLEARANCE_LEVELS.map((c) => <option key={c} value={c}>{c}</option>)}
          </select>
        </div>
        <div>
          <label className="label">Контракт</label>
          <select
            className="input"
            value={value.contract_days ?? ''}
            onChange={(e) => onChange({ ...value, contract_days: e.target.value ? Number(e.target.value) : undefined })}
          >
            <option value="">Будь-який</option>
            {CONTRACT_OPTIONS.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
          </select>
        </div>
        <div className="lg:col-span-2">
          <label className="label">Пошук по ПІБ</label>
          <input
            className="input"
            placeholder="Прізвище, ім'я..."
            value={value.search ?? ''}
            onChange={(e) => onChange({ ...value, search: e.target.value || undefined })}
          />
        </div>
      </div>

      <div className="flex items-center justify-between">
        <span className="text-textm text-sm">
          {activeCount > 0 ? `Активних фільтрів: ${activeCount}` : 'Фільтри не задані'}
        </span>
        <button
          type="button"
          className="btn-secondary"
          disabled={activeCount === 0}
          onClick={() => onChange({})}
        >
          Скинути фільтри
        </button>
      </div>
    </div>
  )
}
