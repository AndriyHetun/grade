import { useNavigate } from 'react-router-dom'
import type { Personnel } from '@/types'
import type { PersonnelSortField } from '@/api/personnel.api'
import StatusBadge from '@/components/common/StatusBadge'
import RankBadge from '@/components/common/RankBadge'

function initials(p: Personnel): string {
  return `${p.last_name[0] ?? ''}${p.first_name[0] ?? ''}`.toUpperCase()
}

function formatDate(s: string | null): string {
  if (!s) return '—'
  const d = new Date(s)
  return d.toLocaleDateString('uk-UA')
}

export interface SortState {
  by: PersonnelSortField
  dir: 'asc' | 'desc'
}

interface Props {
  rows: Personnel[]
  sort?: SortState
  onSort?: (field: PersonnelSortField) => void
}

// Заголовки: [підпис, поле сортування | null якщо несортована колонка]
const COLUMNS: { label: string; field: PersonnelSortField | null; className?: string }[] = [
  { label: '', field: null },
  { label: 'Звання', field: 'rank' },
  { label: 'ПІБ', field: 'last_name' },
  { label: 'Підрозділ', field: 'unit' },
  { label: 'Посада', field: null },
  { label: 'ВОС', field: null },
  { label: 'ШПК', field: null },
  { label: 'Допуск', field: 'clearance' },
  { label: 'Статус', field: 'status', className: 'min-w-[140px] whitespace-nowrap' },
  { label: 'Контракт до', field: 'contract_end' },
]

export default function PersonnelTable({ rows, sort, onSort }: Props) {
  const nav = useNavigate()
  if (rows.length === 0) {
    return <div className="card text-center py-8 text-textm">Немає даних</div>
  }
  return (
    <div className="card overflow-x-auto">
      <table className="table-base">
        <thead>
          <tr>
            {COLUMNS.map((col, i) => {
              const sortable = col.field !== null && !!onSort
              const isActive = sort && col.field === sort.by
              return (
                <th
                  key={i}
                  className={[
                    sortable ? 'cursor-pointer select-none hover:text-gold' : '',
                    col.className ?? '',
                  ].join(' ').trim() || undefined}
                  onClick={sortable ? () => onSort!(col.field!) : undefined}
                >
                  {col.label}
                  {isActive && <span className="ml-1 text-gold">{sort!.dir === 'asc' ? '▲' : '▼'}</span>}
                </th>
              )
            })}
          </tr>
        </thead>
        <tbody>
          {rows.map((p) => (
            <tr
              key={p.id}
              className="cursor-pointer"
              onClick={() => nav(`/personnel/${p.id}`)}
            >
              <td>
                <div className="w-9 h-9 rounded-full bg-mundir-light flex items-center justify-center font-bold text-textp">
                  {initials(p)}
                </div>
              </td>
              <td><RankBadge rank={p.rank} /></td>
              <td className="font-semibold">
                {p.last_name} {p.first_name} {p.middle_name ?? ''}
              </td>
              <td className="text-textm">{p.unit_name ?? '—'}</td>
              <td className="text-textm">{p.position_title ?? '—'}</td>
              <td className="text-textm font-mono text-xs">{p.vos_code ?? '—'}</td>
              <td className="text-textm font-mono text-xs">{p.shpk_code ?? '—'}</td>
              <td className="text-textm">{p.clearance_level ?? '—'}</td>
              <td className="min-w-[140px] whitespace-nowrap"><StatusBadge status={p.status} /></td>
              <td className="text-textm">{formatDate(p.contract_end)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
