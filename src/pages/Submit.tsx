import { useState, type FormEvent } from 'react'

export function Submit() {
  const [copied, setCopied] = useState(false)
  const [draft, setDraft] = useState('')

  function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const data = new FormData(event.currentTarget)
    const text = [
      'Opportunity suggestion for Beyond Boundaries',
      `Title: ${String(data.get('title') ?? '')}`,
      `Organiser: ${String(data.get('organiser') ?? '')}`,
      `Official URL: ${String(data.get('url') ?? '')}`,
      `Category: ${String(data.get('category') ?? '')}`,
      `Notes: ${String(data.get('notes') ?? '')}`,
    ].join('\n')
    setDraft(text)
    setCopied(false)
  }

  async function copyDraft() {
    if (!draft) return
    await navigator.clipboard.writeText(draft)
    setCopied(true)
  }

  return (
    <div className="mx-auto max-w-3xl px-4 py-10 sm:px-6 sm:py-14">
      <p className="text-sm font-semibold tracking-[0.16em] text-accent-dark uppercase">Submit</p>
      <h1 className="mt-3 font-display text-4xl font-semibold sm:text-5xl">Suggest an opportunity</h1>
      <p className="mt-4 text-lg text-muted">
        This version has no inbox and no backend. Fill the form to prepare a note you can keep or send to whoever maintains the list. Please include the official page.
      </p>

      <form onSubmit={onSubmit} className="mt-8 grid gap-4">
        <Field id="title" name="title" label="Opportunity name" required />
        <Field id="organiser" name="organiser" label="Organiser" required />
        <Field id="url" name="url" label="Official URL" type="url" required />
        <label className="grid gap-1 text-sm font-semibold" htmlFor="category">
          Category
          <select id="category" name="category" className="min-h-12 rounded-2xl border border-line bg-card px-3 font-medium">
            <option>Student exchange</option>
            <option>Scholarship</option>
            <option>Grant</option>
            <option>Fellowship</option>
            <option>Conference</option>
            <option>Model UN</option>
            <option>Internship</option>
            <option>Externship</option>
          </select>
        </label>
        <label className="grid gap-1 text-sm font-semibold" htmlFor="notes">
          Anything we should check
          <textarea
            id="notes"
            name="notes"
            rows={4}
            className="rounded-2xl border border-line bg-card px-3 py-3 font-medium"
          />
        </label>
        <button
          type="submit"
          className="min-h-12 rounded-full bg-accent px-5 font-semibold text-white hover:bg-accent-dark"
        >
          Prepare note
        </button>
      </form>

      {draft ? (
        <div className="mt-8 rounded-3xl border border-line bg-card p-5">
          <h2 className="font-semibold">Your note</h2>
          <pre className="mt-3 overflow-x-auto whitespace-pre-wrap text-sm text-muted">{draft}</pre>
          <button
            type="button"
            onClick={copyDraft}
            className="mt-4 min-h-11 rounded-full border border-line px-4 text-sm font-semibold"
          >
            {copied ? 'Copied' : 'Copy note'}
          </button>
        </div>
      ) : null}
    </div>
  )
}

function Field({
  id,
  name,
  label,
  type = 'text',
  required = false,
}: {
  id: string
  name: string
  label: string
  type?: string
  required?: boolean
}) {
  return (
    <label className="grid gap-1 text-sm font-semibold" htmlFor={id}>
      {label}
      <input
        id={id}
        name={name}
        type={type}
        required={required}
        className="min-h-12 rounded-2xl border border-line bg-card px-3 font-medium"
      />
    </label>
  )
}
