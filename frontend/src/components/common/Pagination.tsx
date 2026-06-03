interface Props {
  page: number
  totalPages: number
  onChange: (page: number) => void
}

// Будує список сторінок з «…» для пропусків: 1 … 4 5 [6] 7 8 … 20
function pageItems(page: number, total: number): (number | '…')[] {
  if (total <= 7) return Array.from({ length: total }, (_, i) => i + 1)
  const items: (number | '…')[] = [1]
  const left = Math.max(2, page - 1)
  const right = Math.min(total - 1, page + 1)
  if (left > 2) items.push('…')
  for (let p = left; p <= right; p++) items.push(p)
  if (right < total - 1) items.push('…')
  items.push(total)
  return items
}

function ArrowBtn({ disabled, onClick, children, label }: {
  disabled: boolean; onClick: () => void; children: React.ReactNode; label: string
}) {
  return (
    <button
      type="button"
      aria-label={label}
      title={label}
      disabled={disabled}
      onClick={onClick}
      className="min-w-9 h-9 px-2 rounded-sm border border-bordr text-textm
                 hover:border-gold hover:text-gold disabled:opacity-40 disabled:cursor-not-allowed"
    >
      {children}
    </button>
  )
}

export default function Pagination({ page, totalPages, onChange }: Props) {
  if (totalPages <= 1) return null
  const go = (p: number) => onChange(Math.min(Math.max(1, p), totalPages))

  return (
    <div className="flex items-center justify-center gap-1 flex-wrap">
      <ArrowBtn label="Перша" disabled={page <= 1} onClick={() => go(1)}>«</ArrowBtn>
      <ArrowBtn label="Попередня" disabled={page <= 1} onClick={() => go(page - 1)}>‹</ArrowBtn>

      {pageItems(page, totalPages).map((it, i) =>
        it === '…' ? (
          <span key={`gap-${i}`} className="min-w-9 h-9 flex items-center justify-center text-textm">…</span>
        ) : (
          <button
            key={it}
            type="button"
            onClick={() => go(it)}
            aria-current={it === page ? 'page' : undefined}
            className={`min-w-9 h-9 px-2 rounded-sm border text-sm ${
              it === page
                ? 'bg-gold text-mundir-dark border-gold font-semibold'
                : 'border-bordr text-textp hover:border-gold hover:text-gold'
            }`}
          >
            {it}
          </button>
        ),
      )}

      <ArrowBtn label="Наступна" disabled={page >= totalPages} onClick={() => go(page + 1)}>›</ArrowBtn>
      <ArrowBtn label="Остання" disabled={page >= totalPages} onClick={() => go(totalPages)}>»</ArrowBtn>
    </div>
  )
}
