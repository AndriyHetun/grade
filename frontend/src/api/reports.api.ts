import { api } from './axios'

export type ReportFormat = 'pdf' | 'excel'

async function downloadFile(url: string, params: Record<string, unknown>, suggestedName: string) {
  const res = await api.get(url, { params, responseType: 'blob' })
  const cd = res.headers['content-disposition'] as string | undefined
  let filename = suggestedName
  if (cd) {
    const m = /filename="?([^"]+)"?/i.exec(cd)
    if (m) filename = m[1]
  }
  const blob = new Blob([res.data])
  const link = document.createElement('a')
  link.href = URL.createObjectURL(blob)
  link.download = filename
  link.click()
  setTimeout(() => URL.revokeObjectURL(link.href), 5000)
}

export async function downloadPersonnelList(params: { unit_id?: number; status?: string; category?: string; format: ReportFormat }) {
  const ext = params.format === 'pdf' ? 'pdf' : 'xlsx'
  await downloadFile('/api/reports/personnel-list', params, `personnel_list.${ext}`)
}

export async function downloadStaffing(params: { unit_id?: number; category?: string; format: ReportFormat }) {
  const ext = params.format === 'pdf' ? 'pdf' : 'xlsx'
  await downloadFile('/api/reports/staffing', params, `staffing.${ext}`)
}

export async function downloadAbsences(params: { start_date: string; end_date: string; unit_id?: number; format: ReportFormat }) {
  const ext = params.format === 'pdf' ? 'pdf' : 'xlsx'
  await downloadFile('/api/reports/absences', params, `absences.${ext}`)
}

export async function downloadContractsExpiring(params: { days?: number; unit_id?: number; format: ReportFormat }) {
  const ext = params.format === 'pdf' ? 'pdf' : 'xlsx'
  await downloadFile('/api/reports/contracts-expiring', params, `contracts_expiring.${ext}`)
}

export async function downloadStroyovaZapyska(params: { unit_id?: number; format: ReportFormat }) {
  const ext = params.format === 'pdf' ? 'pdf' : 'xlsx'
  await downloadFile('/api/reports/stroyova-zapyska', params, `stroyova_zapyska.${ext}`)
}

export async function downloadLeaveSchedule(params: { year: number; unit_id?: number; category?: string; format: ReportFormat }) {
  const ext = params.format === 'pdf' ? 'pdf' : 'xlsx'
  await downloadFile('/api/reports/leave-schedule', params, `leave_schedule_${params.year}.${ext}`)
}

export async function downloadVacancies(params: { unit_id?: number; format: ReportFormat }) {
  const ext = params.format === 'pdf' ? 'pdf' : 'xlsx'
  await downloadFile('/api/reports/vacancies', params, `vacancies.${ext}`)
}
