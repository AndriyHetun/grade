import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { listUsers, createUser, deleteUser, updateUser } from '@/api/users.api'
import { useUnitsFlat } from '@/hooks/useUnits'
import ConfirmDialog from '@/components/common/ConfirmDialog'
import { ROLE_LABELS, type UserRole } from '@/types'

export default function UsersPage() {
  const qc = useQueryClient()
  const { data: users } = useQuery({ queryKey: ['users'], queryFn: listUsers })
  const { data: units } = useUnitsFlat()

  const createM = useMutation({
    mutationFn: createUser,
    onSuccess: () => qc.invalidateQueries({ queryKey: ['users'] }),
  })
  const updateM = useMutation({
    mutationFn: ({ id, payload }: { id: number; payload: any }) => updateUser(id, payload),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['users'] }),
  })
  const deleteM = useMutation({
    mutationFn: deleteUser,
    onSuccess: () => qc.invalidateQueries({ queryKey: ['users'] }),
  })

  const [show, setShow] = useState(false)
  const [confirmId, setConfirmId] = useState<number | null>(null)

  return (
    <div className="space-y-4">
      <div className="flex justify-between items-center">
        <h1 className="text-2xl font-bold">Користувачі</h1>
        <button className="btn-primary" onClick={() => setShow(true)}>+ Додати користувача</button>
      </div>

      <div className="card overflow-x-auto">
        <table className="table-base">
          <thead>
            <tr>
              <th>Логін</th><th>ПІБ</th><th>Роль</th><th>Підрозділ</th><th>Активний</th><th></th>
            </tr>
          </thead>
          <tbody>
            {(users ?? []).map((u) => (
              <tr key={u.id}>
                <td className="font-mono">{u.username}</td>
                <td>{u.full_name}</td>
                <td>{ROLE_LABELS[u.role]}</td>
                <td className="text-textm">
                  {u.unit_id
                    ? units?.find((un) => un.id === u.unit_id)?.name ?? `#${u.unit_id}`
                    : '—'}
                </td>
                <td>
                  <input
                    type="checkbox"
                    checked={u.active}
                    onChange={(e) => updateM.mutate({ id: u.id, payload: { active: e.target.checked } })}
                  />
                </td>
                <td>
                  <button className="text-[#E53935] text-sm" onClick={() => setConfirmId(u.id)}>Видалити</button>
                </td>
              </tr>
            ))}
            {(users ?? []).length === 0 && (
              <tr><td colSpan={6} className="text-center text-textm py-4">Немає користувачів</td></tr>
            )}
          </tbody>
        </table>
      </div>

      {show && (
        <UserFormDialog
          units={units ?? []}
          onClose={() => setShow(false)}
          onSubmit={async (v) => { await createM.mutateAsync(v); setShow(false) }}
        />
      )}

      <ConfirmDialog
        open={confirmId !== null}
        title="Видалити користувача?"
        danger
        onConfirm={async () => {
          if (confirmId !== null) await deleteM.mutateAsync(confirmId)
          setConfirmId(null)
        }}
        onCancel={() => setConfirmId(null)}
      />
    </div>
  )
}

function UserFormDialog({
  units, onClose, onSubmit,
}: { units: any[]; onClose: () => void; onSubmit: (v: any) => void }) {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [fullName, setFullName] = useState('')
  const [role, setRole] = useState<UserRole>('VIEWER')
  const [unitId, setUnitId] = useState<number | ''>('')

  return (
    <div className="fixed inset-0 z-40 bg-black/60 flex items-center justify-center p-4">
      <div className="card w-full max-w-md">
        <h3 className="text-lg font-semibold mb-4">Новий користувач</h3>
        <div className="space-y-3">
          <div><label className="label">Логін *</label><input className="input" value={username} onChange={(e) => setUsername(e.target.value)} /></div>
          <div><label className="label">Пароль *</label><input className="input" type="password" value={password} onChange={(e) => setPassword(e.target.value)} /></div>
          <div><label className="label">ПІБ *</label><input className="input" value={fullName} onChange={(e) => setFullName(e.target.value)} /></div>
          <div>
            <label className="label">Роль</label>
            <select className="input" value={role} onChange={(e) => setRole(e.target.value as UserRole)}>
              {Object.entries(ROLE_LABELS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
            </select>
          </div>
          <div>
            <label className="label">Підрозділ (для COMMANDER)</label>
            <select className="input" value={unitId} onChange={(e) => setUnitId(e.target.value ? Number(e.target.value) : '')}>
              <option value="">—</option>
              {units.map((u: any) => <option key={u.id} value={u.id}>{u.name}</option>)}
            </select>
          </div>
        </div>
        <div className="flex justify-end gap-2 mt-5">
          <button className="btn-secondary" onClick={onClose}>Скасувати</button>
          <button
            className="btn-primary"
            disabled={!username || !password || !fullName}
            onClick={() => onSubmit({
              username, password, full_name: fullName, role,
              unit_id: unitId === '' ? null : unitId, active: true,
            })}
          >
            Створити
          </button>
        </div>
      </div>
    </div>
  )
}
