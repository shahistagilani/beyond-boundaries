type Props = {
  saved: boolean
  onToggle: () => void
  label?: string
}

export function SaveButton({ saved, onToggle, label }: Props) {
  return (
    <button
      type="button"
      onClick={onToggle}
      aria-pressed={saved}
      className={`inline-flex min-h-11 items-center justify-center rounded-full border px-4 text-sm font-semibold transition ${
        saved
          ? 'border-ink bg-ink text-paper'
          : 'border-line bg-card text-ink hover:border-ink'
      }`}
    >
      {saved ? 'Saved' : (label ?? 'Save')}
    </button>
  )
}
