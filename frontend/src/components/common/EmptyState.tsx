import { ReactNode } from 'react'

export default function EmptyState({ title, hint }: { title: string; hint?: ReactNode }) {
  return (
    <div className="card text-center py-10">
      <div className="text-textp font-semibold">{title}</div>
      {hint && <div className="text-textm text-sm mt-2">{hint}</div>}
    </div>
  )
}
