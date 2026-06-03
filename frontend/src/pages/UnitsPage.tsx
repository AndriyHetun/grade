import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import UnitTree from '@/components/unit/UnitTree'
import StaffingBar from '@/components/common/StaffingBar'
import EmptyState from '@/components/common/EmptyState'
import ConfirmDialog from '@/components/common/ConfirmDialog'
import { useUnitsTree, useUnitStaffing } from '@/hooks/useUnits'
import { listPositions, createPosition, deletePosition } from '@/api/positions.api'
import { createUnit, deleteUnit, updateUnit } from '@/api/units.api'
import { useAuthStore } from '@/store/auth.store'
import { RANKS, UNIT_TYPE_LABELS, type Unit, type UnitType } from '@/types'

export default function UnitsPage() {
  const qc = useQueryClient()
  const { role } = useAuthStore()
  const canEdit = role === 'ADMIN' || role === 'HR_OFFICER'
  const canDeleteUnit = role === 'ADMIN'

  const { data: tree } = useUnitsTree()
  const [selected, setSelected] = useState<number | null>(null)
  const { data: staffing } = useUnitStaffing(selected)
  const { data: positions } = useQuery({
    queryKey: ['positions', selected],
    queryFn: () => listPositions(selected!),
    enabled: selected !== null,
  })

  const [showAdd, setShowAdd] = useState(false)
  const [showEdit, setShowEdit] = useState(false)
  const [showAddPos, setShowAddPos] = useState(false)
  const [confirmDelUnit, setConfirmDelUnit] = useState(false)

  const allUnits = (tree ?? []).flatMap(flatten)
  const selectedUnit: Unit | undefined = allUnits.find((u) => u.id === selected)

  const addUnitM = useMutation({
    mutationFn: createUnit,
    onSuccess: () => qc.invalidateQueries({ queryKey: ['units'] }),
  })
  const editUnitM = useMutation({
    mutationFn: (payload: Partial<Unit>) => updateUnit(selected!, payload),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['units'] }),
  })
  const delUnitM = useMutation({
    mutationFn: () => deleteUnit(selected!),
    onSuccess: () => {
      setSelected(null)
      qc.invalidateQueries({ queryKey: ['units'] })
    },
  })
  const addPosM = useMutation({
    mutationFn: createPosition,
    onSuccess: () => qc.invalidateQueries({ queryKey: ['positions', selected] }),
  })
  const delPosM = useMutation({
    mutationFn: deletePosition,
    onSuccess: () => qc.invalidateQueries({ queryKey: ['positions', selected] }),
  })

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-2xl font-bold">Підрозділи</h1>
        {canEdit && (
          <button className="btn-primary" onClick={() => setShowAdd(true)}>+ Додати підрозділ</button>
        )}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <UnitTree
          units={tree ?? []}
          selectedId={selected}
          onSelect={setSelected}
        />

        {selected === null ? (
          <EmptyState title="Оберіть підрозділ" hint="для перегляду посад та укомплектованості" />
        ) : (
          <div className="space-y-4">
            {staffing && (
              <div className="card">
                <h3 className="text-lg font-semibold mb-3">{staffing.unit_name}</h3>
                <StaffingBar
                  actual={staffing.actual_count}
                  staff={staffing.staff_count}
                  label="Укомплектованість підрозділу (з підпорядкованими)"
                />
                <div className="mt-4 grid grid-cols-3 gap-2 text-sm">
                  {Object.entries(staffing.by_status).map(([k, v]) => (
                    <div key={k} className="text-textm">{k}: <span className="text-textp">{v}</span></div>
                  ))}
                </div>
                <div className="flex gap-2 mt-4">
                  {canEdit && (
                    <button className="btn-secondary" onClick={() => setShowEdit(true)}>
                      Редагувати
                    </button>
                  )}
                  {canDeleteUnit && (
                    <button className="btn-danger" onClick={() => setConfirmDelUnit(true)}>
                      Видалити підрозділ
                    </button>
                  )}
                </div>
              </div>
            )}

            <div className="card">
              <div className="flex justify-between items-center mb-3">
                <h3 className="text-lg font-semibold">Посади</h3>
                {canEdit && (
                  <button className="btn-secondary" onClick={() => setShowAddPos(true)}>+ Посада</button>
                )}
              </div>
              {(positions ?? []).length === 0 ? (
                <div className="text-textm text-sm">Немає посад</div>
              ) : (
                <table className="table-base">
                  <thead>
                    <tr>
                      <th>Посада</th>
                      <th>Звання</th>
                      <th>Ставок</th>
                      <th>Зайнято</th>
                      {canEdit && <th></th>}
                    </tr>
                  </thead>
                  <tbody>
                    {(positions ?? []).map((p) => (
                      <tr key={p.id}>
                        <td>{p.title}</td>
                        <td className="text-textm">{p.rank_min} – {p.rank_max}</td>
                        <td>{p.count}</td>
                        <td>{p.is_occupied ? 'Так' : 'Ні'}</td>
                        {canEdit && (
                          <td>
                            <button
                              className="text-[#E53935] text-sm"
                              onClick={() => delPosM.mutate(p.id)}
                            >
                              Видалити
                            </button>
                          </td>
                        )}
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </div>
          </div>
        )}
      </div>

      {showAdd && (
        <UnitFormDialog
          onClose={() => setShowAdd(false)}
          onSubmit={async (v) => {
            await addUnitM.mutateAsync(v)
            setShowAdd(false)
          }}
          parentOptions={(tree ?? []).flatMap(flatten)}
        />
      )}

      {showEdit && selectedUnit && (
        <UnitFormDialog
          initial={selectedUnit}
          onClose={() => setShowEdit(false)}
          onSubmit={async (v) => {
            await editUnitM.mutateAsync(v)
            setShowEdit(false)
          }}
          parentOptions={allUnits.filter((u) => !descendantIds(selectedUnit).has(u.id))}
        />
      )}

      {showAddPos && selected !== null && (
        <PositionFormDialog
          onClose={() => setShowAddPos(false)}
          onSubmit={async (v) => {
            await addPosM.mutateAsync({ ...v, unit_id: selected })
            setShowAddPos(false)
          }}
        />
      )}

      <ConfirmDialog
        open={confirmDelUnit}
        title="Видалити підрозділ?"
        message="Усі підпорядковані підрозділи та посади буде також видалено."
        danger
        onConfirm={() => { delUnitM.mutate(); setConfirmDelUnit(false) }}
        onCancel={() => setConfirmDelUnit(false)}
      />
    </div>
  )
}

function flatten(u: Unit): Unit[] {
  return [u, ...(u.children ?? []).flatMap(flatten)]
}

// Сам підрозділ + усі його нащадки — їх не можна обрати батьківським (цикл).
function descendantIds(u: Unit): Set<number> {
  const ids = new Set<number>([u.id])
  for (const c of u.children ?? []) for (const id of descendantIds(c)) ids.add(id)
  return ids
}

const UNIT_TYPES = Object.keys(UNIT_TYPE_LABELS) as UnitType[]

function UnitFormDialog({
  onClose, onSubmit, parentOptions, initial,
}: {
  onClose: () => void
  onSubmit: (v: Partial<Unit>) => void
  parentOptions: Unit[]
  initial?: Unit
}) {
  const isEdit = !!initial
  const [name, setName] = useState(initial?.name ?? '')
  const [shortName, setShortName] = useState(initial?.short_name ?? '')
  const [parentId, setParentId] = useState<number | ''>(initial?.parent_id ?? '')
  const [unitType, setUnitType] = useState<UnitType>(initial?.unit_type ?? 'DEPARTMENT')
  const [staffCount, setStaffCount] = useState(initial?.staff_count ?? 0)
  const [commander, setCommander] = useState(initial?.commander_name ?? '')

  return (
    <div className="fixed inset-0 z-40 bg-black/60 flex items-center justify-center p-4">
      <div className="card w-full max-w-md">
        <h3 className="text-lg font-semibold mb-4">{isEdit ? 'Редагувати підрозділ' : 'Новий підрозділ'}</h3>
        <div className="space-y-3">
          <div><label className="label">Назва *</label><input className="input" value={name} onChange={(e) => setName(e.target.value)} /></div>
          <div><label className="label">Скорочена назва</label><input className="input" value={shortName} onChange={(e) => setShortName(e.target.value)} /></div>
          <div>
            <label className="label">Тип підрозділу</label>
            <select className="input" value={unitType} onChange={(e) => setUnitType(e.target.value as UnitType)}>
              {UNIT_TYPES.map((t) => <option key={t} value={t}>{UNIT_TYPE_LABELS[t]}</option>)}
            </select>
          </div>
          <div>
            <label className="label">Батьківський підрозділ</label>
            <select className="input" value={parentId} onChange={(e) => setParentId(e.target.value ? Number(e.target.value) : '')}>
              <option value="">— (кореневий)</option>
              {parentOptions.map((u) => <option key={u.id} value={u.id}>{u.name}</option>)}
            </select>
          </div>
          <div><label className="label">Штатна чисельність</label><input className="input" type="number" value={staffCount} onChange={(e) => setStaffCount(Number(e.target.value))} /></div>
          <div><label className="label">Командир</label><input className="input" value={commander} onChange={(e) => setCommander(e.target.value)} /></div>
        </div>
        <div className="flex justify-end gap-2 mt-5">
          <button className="btn-secondary" onClick={onClose}>Скасувати</button>
          <button
            className="btn-primary"
            disabled={!name}
            onClick={() => onSubmit({
              name, short_name: shortName || undefined,
              parent_id: parentId === '' ? null : parentId,
              unit_type: unitType,
              staff_count: staffCount, commander_name: commander || undefined,
            })}
          >
            {isEdit ? 'Зберегти' : 'Створити'}
          </button>
        </div>
      </div>
    </div>
  )
}

function PositionFormDialog({
  onClose, onSubmit,
}: { onClose: () => void; onSubmit: (v: any) => void }) {
  const [title, setTitle] = useState('')
  const [rankMin, setRankMin] = useState(RANKS[0])
  const [rankMax, setRankMax] = useState(RANKS[RANKS.length - 1])
  const [count, setCount] = useState(1)

  return (
    <div className="fixed inset-0 z-40 bg-black/60 flex items-center justify-center p-4">
      <div className="card w-full max-w-md">
        <h3 className="text-lg font-semibold mb-4">Нова посада</h3>
        <div className="space-y-3">
          <div><label className="label">Назва *</label><input className="input" value={title} onChange={(e) => setTitle(e.target.value)} /></div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="label">Звання від</label>
              <select className="input" value={rankMin} onChange={(e) => setRankMin(e.target.value as any)}>
                {RANKS.map((r) => <option key={r} value={r}>{r}</option>)}
              </select>
            </div>
            <div>
              <label className="label">Звання до</label>
              <select className="input" value={rankMax} onChange={(e) => setRankMax(e.target.value as any)}>
                {RANKS.map((r) => <option key={r} value={r}>{r}</option>)}
              </select>
            </div>
          </div>
          <div><label className="label">Кількість ставок</label><input className="input" type="number" value={count} onChange={(e) => setCount(Number(e.target.value))} min={1} /></div>
        </div>
        <div className="flex justify-end gap-2 mt-5">
          <button className="btn-secondary" onClick={onClose}>Скасувати</button>
          <button
            className="btn-primary"
            disabled={!title}
            onClick={() => onSubmit({ title, rank_min: rankMin, rank_max: rankMax, count })}
          >
            Створити
          </button>
        </div>
      </div>
    </div>
  )
}
