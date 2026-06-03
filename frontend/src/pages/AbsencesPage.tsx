import { useMemo, useState } from 'react'

import { useAbsences } from '@/hooks/useAbsences'
import { useUnitsTree } from '@/hooks/useUnits'
import { ABSENCE_TYPES, type AbsenceType, type Unit } from '@/types'

const TYPE_COLORS: Record<AbsenceType, string> = {
  LEAVE:      '#F39200',
  DETACHMENT: '#6B9FD4',
  SICK_LEAVE: '#E53935',
  OTHER:      '#707276',
}

type Crumb = { id: number | null; name: string }

export default function AbsencesPage() {
  const [type, setType] = useState<AbsenceType | undefined>(undefined)
  const [start, setStart] = useState('')
  const [end, setEnd] = useState('')

  // Drill-down stack: [root, faculty, kafedra, ...]
  // null = «Усі підрозділи».
  const [path, setPath] = useState<Crumb[]>([{ id: null, name: 'Усі підрозділи' }])
  const current = path[path.length - 1]

  const { data: tree } = useUnitsTree()

  // Children at the current drill-down level.
  const children = useMemo<Unit[]>(() => {
    if (!tree) return []
    if (current.id === null) return tree
    const node = findNode(tree, current.id)
    return node?.children ?? []
  }, [tree, current.id])

  const { data: absences } = useAbsences({
    unit_id: current.id ?? undefined,
    type,
    start_date: start || undefined,
    end_date: end || undefined,
  })

  function drillInto(u: Unit) {
    setPath((p) => [...p, { id: u.id, name: u.short_name || u.name }])
  }
  function jumpTo(idx: number) {
    setPath((p) => p.slice(0, idx + 1))
  }

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Відсутності</h1>

      {/* Breadcrumbs */}
      <nav aria-label="Навігація підрозділами" className="flex items-center flex-wrap gap-1 text-sm">
        {path.map((c, i) => {
          const isLast = i === path.length - 1
          return (
            <span key={`${c.id}-${i}`} className="flex items-center gap-1">
              {i > 0 && <span className="text-textm">›</span>}
              {isLast ? (
                <span className="font-semibold text-textp" aria-current="page">{c.name}</span>
              ) : (
                <button
                  type="button"
                  className="text-gold hover:underline"
                  onClick={() => jumpTo(i)}
                >
                  {c.name}
                </button>
              )}
            </span>
          )
        })}
      </nav>

      {/* Filters */}
      <div className="card grid grid-cols-1 md:grid-cols-3 gap-3">
        <div>
          <label className="label">Тип</label>
          <select className="input" value={type ?? ''} onChange={(e) => setType((e.target.value || undefined) as AbsenceType | undefined)}>
            <option value="">Усі</option>
            {ABSENCE_TYPES.map((t) => <option key={t.value} value={t.value}>{t.label}</option>)}
          </select>
        </div>
        <div>
          <label className="label">З</label>
          <input className="input" type="date" value={start} onChange={(e) => setStart(e.target.value)} />
        </div>
        <div>
          <label className="label">По</label>
          <input className="input" type="date" value={end} onChange={(e) => setEnd(e.target.value)} />
        </div>
      </div>

      {/* Drill-down to children */}
      {children.length > 0 && (
        <div className="card">
          <h3 className="text-sm uppercase tracking-wide text-textm mb-2">Опуститися рівнем нижче</h3>
          <div className="flex flex-wrap gap-2">
            {children.map((u) => (
              <button
                key={u.id}
                onClick={() => drillInto(u)}
                className="px-3 py-1.5 rounded-sm border border-bordr text-sm hover:border-gold hover:text-gold"
                title={u.name}
              >
                {u.short_name || u.name}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Absences table */}
      <div className="card overflow-x-auto">
        <table className="table-base">
          <thead>
            <tr>
              <th>ПІБ</th><th>Тип</th><th>Підрозділ</th>
              <th>Початок</th><th>Кінець</th><th>Підстава</th>
            </tr>
          </thead>
          <tbody>
            {(absences ?? []).map((a) => (
              <tr key={a.id}>
                <td className="font-semibold">{a.personnel_name ?? '—'}</td>
                <td>
                  <span className="badge" style={{ backgroundColor: '#1e1c12', color: TYPE_COLORS[a.type] }}>
                    {ABSENCE_TYPES.find((t) => t.value === a.type)?.label ?? a.type}
                  </span>
                </td>
                <td className="text-textm">{a.unit_name ?? '—'}</td>
                <td>{new Date(a.start_date).toLocaleDateString('uk-UA')}</td>
                <td>{new Date(a.end_date).toLocaleDateString('uk-UA')}</td>
                <td className="text-textm">{a.reason ?? '—'}</td>
              </tr>
            ))}
            {(absences ?? []).length === 0 && (
              <tr><td colSpan={6} className="text-center text-textm py-6">Немає відсутностей у вибраному підрозділі</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}

function findNode(tree: Unit[], id: number): Unit | null {
  for (const u of tree) {
    if (u.id === id) return u
    if (u.children) {
      const f = findNode(u.children, id)
      if (f) return f
    }
  }
  return null
}
