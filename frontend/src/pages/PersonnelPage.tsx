import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import PersonnelFilters, { type PersonnelFiltersValue } from '@/components/personnel/PersonnelFilters'
import PersonnelTable, { type SortState } from '@/components/personnel/PersonnelTable'
import Pagination from '@/components/common/Pagination'
import { usePersonnelList } from '@/hooks/usePersonnel'
import { useAuthStore } from '@/store/auth.store'
import type { PersonnelSortField } from '@/api/personnel.api'

export default function PersonnelPage() {
  const nav = useNavigate()
  const { role } = useAuthStore()
  const canCreate = role === 'ADMIN' || role === 'HR_OFFICER' || role === 'COMMANDER'
  const canManageUnits = role === 'ADMIN' || role === 'HR_OFFICER' || role === 'VIEWER'
  const [filters, setFilters] = useState<PersonnelFiltersValue>({})
  const [sort, setSort] = useState<SortState>({ by: 'last_name', dir: 'asc' })
  const [page, setPage] = useState(1)
  const [size, setSize] = useState(50)
  const { data, isLoading } = usePersonnelList({
    ...filters,
    sort_by: sort.by,
    sort_dir: sort.dir,
    page,
    size,
  })

  const totalPages = data ? Math.max(1, Math.ceil(data.total / size)) : 1

  function handleSort(field: PersonnelSortField) {
    setSort((s) => (s.by === field ? { by: field, dir: s.dir === 'asc' ? 'desc' : 'asc' } : { by: field, dir: 'asc' }))
    setPage(1)
  }

  return (
    <div className="space-y-4">
      <div className="flex justify-between items-center flex-wrap gap-2">
        <h1 className="text-2xl font-bold">Особовий склад</h1>
        <div className="flex gap-2">
          {canManageUnits && (
            <button className="btn-secondary" onClick={() => nav('/units')}>
              Структура підрозділів
            </button>
          )}
          {canCreate && (
            <button className="btn-primary" onClick={() => nav('/personnel/new')}>
              + Додати особу
            </button>
          )}
        </div>
      </div>

      <PersonnelFilters value={filters} onChange={(v) => { setFilters(v); setPage(1) }} />

      {isLoading ? (
        <div className="text-textm">Завантаження...</div>
      ) : (
        <>
          <PersonnelTable rows={data?.items ?? []} sort={sort} onSort={handleSort} />

          {data && data.total > 0 && (
            <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-3 text-sm">
              <div className="flex items-center gap-2 text-textm">
                <span>Записів: <b>{data.total}</b></span>
                <span>·</span>
                <label className="flex items-center gap-1">
                  На сторінці:
                  <select
                    className="input !w-auto !py-1"
                    value={size}
                    onChange={(e) => { setSize(Number(e.target.value)); setPage(1) }}
                  >
                    {[25, 50, 100, 200].map((n) => <option key={n} value={n}>{n}</option>)}
                  </select>
                </label>
              </div>

              <Pagination page={page} totalPages={totalPages} onChange={setPage} />
            </div>
          )}
        </>
      )}
    </div>
  )
}
