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
      className={`inline-flex min-h-11 items-center justify-center rounded-full border-[3px] border-ink px-4 text-sm font-extrabold ${
        saved ? 'bg-ink text-paper' : 'bg-sun text-ink'
      }`}
    >
      {saved ? 'Saved' : (label ?? 'Save')}
    </button>
  )
}
