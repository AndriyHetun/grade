import { ReactNode } from 'react'

interface Props {
  open: boolean
  title: string
  message?: ReactNode
  onConfirm: () => void
  onCancel: () => void
  confirmText?: string
  cancelText?: string
  danger?: boolean
}

export default function ConfirmDialog({
  open, title, message, onConfirm, onCancel,
  confirmText = 'Підтвердити', cancelText = 'Скасувати', danger,
}: Props) {
  if (!open) return null
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60">
      <div className="card w-full max-w-md">
        <h3 className="text-lg font-semibold text-textp mb-2">{title}</h3>
        {message && <div className="text-textm mb-4">{message}</div>}
        <div className="flex justify-end gap-2">
          <button className="btn-secondary" onClick={onCancel}>{cancelText}</button>
          <button
            className={danger ? 'btn-danger' : 'btn-primary'}
            onClick={onConfirm}
          >
            {confirmText}
          </button>
        </div>
      </div>
    </div>
  )
}
