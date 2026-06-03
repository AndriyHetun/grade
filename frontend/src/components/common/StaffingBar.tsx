interface Props { actual: number; staff: number; label?: string }

export default function StaffingBar({ actual, staff, label }: Props) {
  const pct = staff > 0 ? Math.min(100, (actual / staff) * 100) : 0
  const color = pct < 50 ? '#E53935' : pct < 80 ? '#F39200' : '#4CAF50'
  return (
    <div>
      {label && <div className="text-xs text-textm mb-1">{label}</div>}
      <div className="relative w-full h-3 bg-mundir-dark border border-bordr rounded-sm overflow-hidden">
        <div
          className="h-full transition-all"
          style={{ width: `${pct}%`, backgroundColor: color }}
        />
      </div>
      <div className="text-xs text-textp mt-1">
        {actual} / {staff} ({pct.toFixed(0)}%)
      </div>
    </div>
  )
}
