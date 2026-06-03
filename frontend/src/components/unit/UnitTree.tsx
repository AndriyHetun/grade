import { useState } from 'react'
import type { Unit } from '@/types'

interface Props {
  units: Unit[]
  selectedId: number | null
  onSelect: (id: number) => void
}

interface NodeProps {
  unit: Unit
  selectedId: number | null
  onSelect: (id: number) => void
  depth: number
}

function Node({ unit, selectedId, onSelect, depth }: NodeProps) {
  const [open, setOpen] = useState(true)
  const hasChildren = (unit.children?.length ?? 0) > 0
  const isSel = selectedId === unit.id

  return (
    <div>
      <div
        className={`flex items-center gap-2 px-2 py-1.5 cursor-pointer rounded-sm ${
          isSel ? 'bg-gold text-mundir-dark' : 'hover:bg-mundir-light'
        }`}
        style={{ paddingLeft: depth * 16 + 8 }}
        onClick={() => onSelect(unit.id)}
      >
        {hasChildren ? (
          <button
            onClick={(e) => { e.stopPropagation(); setOpen(!open) }}
            className="text-xs w-4"
          >
            {open ? '▾' : '▸'}
          </button>
        ) : (
          <span className="w-4" />
        )}
        <span className="font-semibold text-sm">{unit.short_name || unit.name}</span>
        <span className={`text-xs ml-auto ${isSel ? 'text-mundir-dark' : 'text-textm'}`}>
          штат: {unit.staff_count}
        </span>
      </div>
      {open && hasChildren && (
        <div>
          {unit.children!.map((c) => (
            <Node key={c.id} unit={c} selectedId={selectedId} onSelect={onSelect} depth={depth + 1} />
          ))}
        </div>
      )}
    </div>
  )
}

export default function UnitTree({ units, selectedId, onSelect }: Props) {
  return (
    <div className="card">
      {units.map((u) => (
        <Node key={u.id} unit={u} selectedId={selectedId} onSelect={onSelect} depth={0} />
      ))}
    </div>
  )
}
