import { useEffect } from 'react'
import { useForm } from 'react-hook-form'
import { useUnitsFlat } from '@/hooks/useUnits'
import { useQuery } from '@tanstack/react-query'
import { listPositions } from '@/api/positions.api'
import {
  CLEARANCE_LEVELS,
  CONTRACT_TYPES,
  RANKS,
  STATUS_LABELS,
  type PersonnelDetail,
} from '@/types'

interface Props {
  initial?: Partial<PersonnelDetail>
  onSubmit: (data: any) => Promise<void> | void
  submitLabel?: string
}

export default function PersonnelForm({ initial, onSubmit, submitLabel = 'Зберегти' }: Props) {
  const { register, handleSubmit, watch, reset } = useForm<any>({
    defaultValues: {
      rank: 'Солдат',
      status: 'ACTIVE',
      clearance_level: 'Немає',
      ...initial,
    },
  })

  useEffect(() => {
    if (initial) reset({ ...initial })
  }, [initial, reset])

  const unitId = watch('unit_id')
  const { data: units } = useUnitsFlat()
  const { data: positions } = useQuery({
    queryKey: ['positions', unitId],
    queryFn: () => listPositions(unitId ? Number(unitId) : undefined),
    enabled: unitId !== undefined && unitId !== '',
  })

  const onValid = async (raw: any) => {
    const cleaned: any = {}
    for (const [k, v] of Object.entries(raw)) {
      if (v === '' || v === undefined) continue
      cleaned[k] = (typeof v === 'string' && /(_id|graduation_year)$/.test(k)) ? Number(v) : v
    }
    await onSubmit(cleaned)
  }

  return (
    <form onSubmit={handleSubmit(onValid)} className="space-y-6">
      <div className="card">
        <h3 className="text-lg font-semibold mb-4">Особисті дані</h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div><label className="label">Прізвище *</label><input className="input" {...register('last_name', { required: true })} /></div>
          <div><label className="label">Ім'я *</label><input className="input" {...register('first_name', { required: true })} /></div>
          <div><label className="label">По батькові</label><input className="input" {...register('middle_name')} /></div>
          <div><label className="label">Дата народження</label><input className="input" type="date" {...register('birth_date')} /></div>
          <div>
            <label className="label">Стать</label>
            <select className="input" {...register('gender')}>
              <option value="">—</option>
              <option value="Ч">Чоловіча</option>
              <option value="Ж">Жіноча</option>
            </select>
          </div>
          <div><label className="label">РНОКПП</label><input className="input" {...register('tax_number')} /></div>
          <div className="md:col-span-3"><label className="label">Адреса</label><input className="input" {...register('address')} /></div>
          <div><label className="label">Телефон</label><input className="input" {...register('phone')} /></div>
          <div><label className="label">Email</label><input className="input" {...register('email')} /></div>
          <div><label className="label">Контакт для екстреного зв'язку</label><input className="input" {...register('emergency_contact')} /></div>
        </div>
      </div>

      <div className="card">
        <h3 className="text-lg font-semibold mb-4">Військові дані</h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div><label className="label">№ військового квитка</label><input className="input" {...register('military_id')} /></div>
          <div><label className="label">ВОС</label><input className="input" placeholder="напр. 531000" {...register('vos_code')} /></div>
          <div><label className="label">ШПК</label><input className="input" placeholder="штатно-посадовий код" {...register('shpk_code')} /></div>
          <div>
            <label className="label">Звання *</label>
            <select className="input" {...register('rank', { required: true })}>
              {RANKS.map((r) => <option key={r} value={r}>{r}</option>)}
            </select>
          </div>
          <div>
            <label className="label">Статус</label>
            <select className="input" {...register('status')}>
              {Object.entries(STATUS_LABELS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
            </select>
          </div>
          <div>
            <label className="label">Підрозділ</label>
            <select className="input" {...register('unit_id')}>
              <option value="">—</option>
              {(units ?? []).map((u) => <option key={u.id} value={u.id}>{u.name}</option>)}
            </select>
          </div>
          <div>
            <label className="label">Посада</label>
            <select className="input" {...register('position_id')}>
              <option value="">—</option>
              {(positions ?? []).map((p) => <option key={p.id} value={p.id}>{p.title}</option>)}
            </select>
          </div>
          <div><label className="label">Дата прийняття</label><input className="input" type="date" {...register('hire_date')} /></div>
        </div>
      </div>

      <div className="card">
        <h3 className="text-lg font-semibold mb-4">Допуск і освіта</h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="label">Рівень допуску</label>
            <select className="input" {...register('clearance_level')}>
              {CLEARANCE_LEVELS.map((c) => <option key={c} value={c}>{c}</option>)}
            </select>
          </div>
          <div><label className="label">Допуск чинний до</label><input className="input" type="date" {...register('clearance_expires')} /></div>
          <div className="md:col-span-3"><label className="label">Освіта</label><input className="input" {...register('education')} /></div>
          <div><label className="label">Рік випуску</label><input className="input" type="number" {...register('graduation_year')} /></div>
        </div>
      </div>

      <div className="card">
        <h3 className="text-lg font-semibold mb-4">Контракт</h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="label">Тип контракту</label>
            <select className="input" {...register('contract_type')}>
              <option value="">—</option>
              {CONTRACT_TYPES.map((c) => <option key={c.value} value={c.value}>{c.label}</option>)}
            </select>
          </div>
          <div><label className="label">Початок контракту</label><input className="input" type="date" {...register('contract_start')} /></div>
          <div><label className="label">Кінець контракту</label><input className="input" type="date" {...register('contract_end')} /></div>
        </div>
      </div>

      <div className="flex justify-end">
        <button type="submit" className="btn-primary">{submitLabel}</button>
      </div>
    </form>
  )
}
