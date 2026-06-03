import { useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import PersonnelForm from '@/components/personnel/PersonnelForm'
import StatusBadge from '@/components/common/StatusBadge'
import RankBadge from '@/components/common/RankBadge'
import ConfirmDialog from '@/components/common/ConfirmDialog'
import {
  useCreatePersonnel,
  useDeletePersonnel,
  usePersonnel,
  useUpdatePersonnel,
} from '@/hooks/usePersonnel'
import {
  createContract,
  documentDownloadUrl,
  deleteDocument,
  listContracts,
  listDocuments,
  uploadDocument,
} from '@/api/personnel.api'
import {
  useCreateAbsence,
  useDeleteAbsence,
  usePersonAbsences,
} from '@/hooks/useAbsences'
import { listPersonEvents } from '@/api/events.api'
import { useAuthStore } from '@/store/auth.store'
import { ABSENCE_TYPES, CONTRACT_TYPES } from '@/types'

type Tab = 'data' | 'absences' | 'contracts' | 'documents' | 'events'

export default function PersonnelCardPage() {
  const { id } = useParams()
  const parsedId = id ? Number(id) : null
  const isNew = id === undefined || id === 'new'
  const personId =
    !isNew && parsedId !== null && Number.isInteger(parsedId) && parsedId > 0
      ? parsedId
      : null
  const nav = useNavigate()
  const { role } = useAuthStore()
  const canEditRecords = role === 'ADMIN' || role === 'HR_OFFICER'
  const canDelete = role === 'ADMIN'

  const [tab, setTab] = useState<Tab>('data')
  const [confirmDel, setConfirmDel] = useState(false)

  const { data: person, isLoading } = usePersonnel(personId)
  const createM = useCreatePersonnel()
  const updateM = useUpdatePersonnel(personId ?? 0)
  const deleteM = useDeletePersonnel()

  if (isNew) {
    return (
      <div className="space-y-4">
        <h1 className="text-2xl font-bold">Нова особа</h1>
        <PersonnelForm
          onSubmit={async (data) => {
            const created = await createM.mutateAsync(data)
            nav(`/personnel/${created.id}`)
          }}
          submitLabel="Створити"
        />
      </div>
    )
  }

  if (personId === null) {
    return <div className="text-textm">Некоректний ідентифікатор особи</div>
  }

  if (isLoading || !person) {
    return <div className="text-textm">Завантаження...</div>
  }

  return (
    <div className="space-y-4">
      <div className="card flex flex-wrap items-start gap-4">
        <div className="w-16 h-16 rounded-full bg-mundir flex items-center justify-center text-2xl font-bold">
          {person.last_name[0]}{person.first_name[0]}
        </div>
        <div className="flex-1">
          <div className="flex items-center gap-3 flex-wrap">
            <h1 className="text-2xl font-bold">
              {person.last_name} {person.first_name} {person.middle_name ?? ''}
            </h1>
            <RankBadge rank={person.rank} />
            <StatusBadge status={person.status} />
          </div>
          <div className="text-textm text-sm mt-1">
            {person.unit_name ?? '—'} {person.position_title && `• ${person.position_title}`}
          </div>
        </div>
        {canDelete && !person.dismiss_date && (
          <button className="btn-danger" onClick={() => setConfirmDel(true)}>Звільнити</button>
        )}
      </div>

      <div className="flex gap-1 border-b border-bordr">
        {([
          ['data',      'Особисті дані'],
          ['absences',  'Відсутності'],
          ['contracts', 'Контракти'],
          ['documents', 'Документи'],
          ['events',    'Журнал подій'],
        ] as [Tab, string][]).map(([key, label]) => (
          <button
            key={key}
            onClick={() => setTab(key)}
            className={`px-4 py-2 text-sm font-semibold ${
              tab === key
                ? 'text-gold border-b-2 border-gold'
                : 'text-textm hover:text-textp'
            }`}
          >
            {label}
          </button>
        ))}
      </div>

      {tab === 'data' && (
        <PersonnelForm
          initial={person}
          onSubmit={async (data) => { await updateM.mutateAsync(data) }}
          submitLabel="Зберегти зміни"
        />
      )}

      {tab === 'absences'  && <AbsencesTab personId={person.id} canEdit={canEditRecords} />}
      {tab === 'contracts' && <ContractsTab personId={person.id} canEdit={canEditRecords} />}
      {tab === 'documents' && <DocumentsTab personId={person.id} canEdit={canEditRecords} />}
      {tab === 'events'    && <EventsTab personId={person.id} />}

      <ConfirmDialog
        open={confirmDel}
        title="Звільнити з військової служби?"
        message="Особу буде позначено як звільнену, посада звільниться."
        danger
        onConfirm={async () => {
          await deleteM.mutateAsync(person.id)
          setConfirmDel(false)
          nav('/personnel')
        }}
        onCancel={() => setConfirmDel(false)}
      />
    </div>
  )
}

function AbsencesTab({ personId, canEdit }: { personId: number; canEdit: boolean }) {
  const { data, isLoading } = usePersonAbsences(personId)
  const createM = useCreateAbsence(personId)
  const deleteM = useDeleteAbsence(personId)
  const [show, setShow] = useState(false)

  return (
    <div className="space-y-3">
      {canEdit && (
        <button className="btn-primary" onClick={() => setShow(true)}>+ Додати відсутність</button>
      )}
      {isLoading ? <div className="text-textm">Завантаження...</div> : (
        <div className="card overflow-x-auto">
          <table className="table-base">
            <thead>
              <tr>
                <th>Тип</th><th>Початок</th><th>Кінець</th>
                <th>Підстава</th><th>Наказ</th>{canEdit && <th></th>}
              </tr>
            </thead>
            <tbody>
              {(data ?? []).map((a) => (
                <tr key={a.id}>
                  <td>{ABSENCE_TYPES.find((t) => t.value === a.type)?.label ?? a.type}</td>
                  <td>{new Date(a.start_date).toLocaleDateString('uk-UA')}</td>
                  <td>{new Date(a.end_date).toLocaleDateString('uk-UA')}</td>
                  <td className="text-textm">{a.reason ?? '—'}</td>
                  <td className="text-textm">{a.order_number ?? '—'}</td>
                  {canEdit && (
                    <td>
                      <button className="text-[#E53935] text-sm" onClick={() => deleteM.mutate(a.id)}>
                        Видалити
                      </button>
                    </td>
                  )}
                </tr>
              ))}
              {(data ?? []).length === 0 && (
                <tr><td colSpan={6} className="text-center text-textm py-4">Немає відсутностей</td></tr>
              )}
            </tbody>
          </table>
        </div>
      )}
      {show && <AbsenceFormDialog onClose={() => setShow(false)} onSubmit={async (v) => {
        await createM.mutateAsync(v); setShow(false)
      }} />}
    </div>
  )
}

function AbsenceFormDialog({ onClose, onSubmit }: { onClose: () => void; onSubmit: (v: any) => void }) {
  const [type, setType] = useState(ABSENCE_TYPES[0].value)
  const [start, setStart] = useState('')
  const [end, setEnd] = useState('')
  const [reason, setReason] = useState('')
  const [order, setOrder] = useState('')

  return (
    <div className="fixed inset-0 z-40 bg-black/60 flex items-center justify-center p-4">
      <div className="card w-full max-w-md">
        <h3 className="text-lg font-semibold mb-4">Нова відсутність</h3>
        <div className="space-y-3">
          <div>
            <label className="label">Тип</label>
            <select className="input" value={type} onChange={(e) => setType(e.target.value as any)}>
              {ABSENCE_TYPES.map((t) => <option key={t.value} value={t.value}>{t.label}</option>)}
            </select>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div><label className="label">Початок *</label><input className="input" type="date" value={start} onChange={(e) => setStart(e.target.value)} /></div>
            <div><label className="label">Кінець *</label><input className="input" type="date" value={end} onChange={(e) => setEnd(e.target.value)} /></div>
          </div>
          <div><label className="label">Підстава</label><input className="input" value={reason} onChange={(e) => setReason(e.target.value)} /></div>
          <div><label className="label">№ наказу</label><input className="input" value={order} onChange={(e) => setOrder(e.target.value)} /></div>
        </div>
        <div className="flex justify-end gap-2 mt-5">
          <button className="btn-secondary" onClick={onClose}>Скасувати</button>
          <button className="btn-primary" disabled={!start || !end} onClick={() => onSubmit({
            type, start_date: start, end_date: end,
            reason: reason || undefined, order_number: order || undefined,
          })}>Створити</button>
        </div>
      </div>
    </div>
  )
}

function ContractsTab({ personId, canEdit }: { personId: number; canEdit: boolean }) {
  const qc = useQueryClient()
  const { data } = useQuery({ queryKey: ['contracts', personId], queryFn: () => listContracts(personId) })
  const createM = useMutation({
    mutationFn: (v: any) => createContract(personId, v),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['contracts', personId] })
      qc.invalidateQueries({ queryKey: ['personnel', personId] })
    },
  })
  const [show, setShow] = useState(false)

  return (
    <div className="space-y-3">
      {canEdit && <button className="btn-primary" onClick={() => setShow(true)}>+ Новий контракт</button>}
      <div className="card overflow-x-auto">
        <table className="table-base">
          <thead>
            <tr>
              <th>Тип</th><th>Початок</th><th>Кінець</th><th>Наказ</th><th>Поточний</th>
            </tr>
          </thead>
          <tbody>
            {(data ?? []).map((c) => (
              <tr key={c.id}>
                <td>{CONTRACT_TYPES.find((t) => t.value === c.contract_type)?.label ?? c.contract_type}</td>
                <td>{new Date(c.start_date).toLocaleDateString('uk-UA')}</td>
                <td>{c.end_date ? new Date(c.end_date).toLocaleDateString('uk-UA') : '—'}</td>
                <td className="text-textm">{c.order_number ?? '—'}</td>
                <td>{c.is_current ? <span className="text-gold">●</span> : ''}</td>
              </tr>
            ))}
            {(data ?? []).length === 0 && (
              <tr><td colSpan={5} className="text-center text-textm py-4">Немає контрактів</td></tr>
            )}
          </tbody>
        </table>
      </div>
      {show && <ContractFormDialog onClose={() => setShow(false)} onSubmit={async (v) => {
        await createM.mutateAsync(v); setShow(false)
      }} />}
    </div>
  )
}

function ContractFormDialog({ onClose, onSubmit }: { onClose: () => void; onSubmit: (v: any) => void }) {
  const [type, setType] = useState(CONTRACT_TYPES[0].value)
  const [start, setStart] = useState('')
  const [end, setEnd] = useState('')
  const [order, setOrder] = useState('')

  return (
    <div className="fixed inset-0 z-40 bg-black/60 flex items-center justify-center p-4">
      <div className="card w-full max-w-md">
        <h3 className="text-lg font-semibold mb-4">Новий контракт</h3>
        <div className="space-y-3">
          <div>
            <label className="label">Тип</label>
            <select className="input" value={type} onChange={(e) => setType(e.target.value as any)}>
              {CONTRACT_TYPES.map((t) => <option key={t.value} value={t.value}>{t.label}</option>)}
            </select>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div><label className="label">Початок *</label><input className="input" type="date" value={start} onChange={(e) => setStart(e.target.value)} /></div>
            <div><label className="label">Кінець</label><input className="input" type="date" value={end} onChange={(e) => setEnd(e.target.value)} /></div>
          </div>
          <div><label className="label">№ наказу</label><input className="input" value={order} onChange={(e) => setOrder(e.target.value)} /></div>
        </div>
        <div className="flex justify-end gap-2 mt-5">
          <button className="btn-secondary" onClick={onClose}>Скасувати</button>
          <button className="btn-primary" disabled={!start} onClick={() => onSubmit({
            contract_type: type, start_date: start,
            end_date: end || undefined, order_number: order || undefined,
          })}>Створити</button>
        </div>
      </div>
    </div>
  )
}

function DocumentsTab({ personId, canEdit }: { personId: number; canEdit: boolean }) {
  const qc = useQueryClient()
  const { data } = useQuery({ queryKey: ['documents', personId], queryFn: () => listDocuments(personId) })
  const uploadM = useMutation({
    mutationFn: ({ file, title }: { file: File; title: string }) => uploadDocument(personId, file, title),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['documents', personId] }),
  })
  const deleteM = useMutation({
    mutationFn: (did: number) => deleteDocument(personId, did),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['documents', personId] }),
  })
  const [title, setTitle] = useState('')
  const [file, setFile] = useState<File | null>(null)

  return (
    <div className="space-y-3">
      {canEdit && (
        <div className="card flex flex-wrap items-end gap-3">
          <div className="flex-1 min-w-[200px]">
            <label className="label">Назва документа</label>
            <input className="input" value={title} onChange={(e) => setTitle(e.target.value)} />
          </div>
          <div>
            <label className="label">Файл</label>
            <input type="file" onChange={(e) => setFile(e.target.files?.[0] ?? null)} className="text-textp" />
          </div>
          <button
            className="btn-primary"
            disabled={!title || !file || uploadM.isPending}
            onClick={async () => {
              if (!file) return
              await uploadM.mutateAsync({ file, title })
              setTitle(''); setFile(null)
            }}
          >
            Завантажити
          </button>
        </div>
      )}

      <div className="card overflow-x-auto">
        <table className="table-base">
          <thead>
            <tr><th>Назва</th><th>Розмір, KB</th><th>Завантажено</th><th></th></tr>
          </thead>
          <tbody>
            {(data ?? []).map((d) => (
              <tr key={d.id}>
                <td>{d.title}</td>
                <td>{(d.file_size / 1024).toFixed(1)}</td>
                <td className="text-textm">{new Date(d.uploaded_at).toLocaleString('uk-UA')}</td>
                <td>
                  <a className="text-gold mr-3" href={documentDownloadUrl(personId, d.id)} target="_blank" rel="noreferrer">Завантажити</a>
                  {canEdit && (
                    <button className="text-[#E53935]" onClick={() => deleteM.mutate(d.id)}>Видалити</button>
                  )}
                </td>
              </tr>
            ))}
            {(data ?? []).length === 0 && (
              <tr><td colSpan={4} className="text-center text-textm py-4">Немає документів</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}

function EventsTab({ personId }: { personId: number }) {
  const { data } = useQuery({ queryKey: ['events', personId], queryFn: () => listPersonEvents(personId) })
  return (
    <div className="card">
      {(data ?? []).length === 0 ? (
        <div className="text-textm text-sm text-center py-4">Немає подій</div>
      ) : (
        <ul className="relative ml-4 border-l border-bordr space-y-4 pl-4">
          {(data ?? []).map((e) => (
            <li key={e.id} className="relative">
              <span className="absolute -left-[1.4rem] top-1.5 w-3 h-3 rounded-full bg-gold" />
              <div className="text-xs text-textm">
                {new Date(e.event_date).toLocaleDateString('uk-UA')}
                {' • '}{e.event_type}{e.created_by_name && ` • ${e.created_by_name}`}
              </div>
              <div className="font-semibold">{e.description}</div>
              {e.order_number && <div className="text-xs text-textm">Наказ: {e.order_number}</div>}
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
