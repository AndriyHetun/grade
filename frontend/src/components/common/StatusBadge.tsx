import type { PersonnelStatus } from '@/types'
import { STATUS_LABELS } from '@/types'

const STYLES: Record<PersonnelStatus, { bg: string; fg: string }> = {
  ACTIVE:    { bg: '#1a3020', fg: '#4CAF50' },
  ON_LEAVE:  { bg: '#3d2e00', fg: '#F39200' },
  DETACHED:  { bg: '#1a2a4a', fg: '#6B9FD4' },
  SICK:      { bg: '#3d1a1a', fg: '#E53935' },
}

export default function StatusBadge({ status }: { status: PersonnelStatus }) {
  const s = STYLES[status]
  return (
    <span className="badge" style={{ backgroundColor: s.bg, color: s.fg }}>
      {STATUS_LABELS[status]}
    </span>
  )
}
