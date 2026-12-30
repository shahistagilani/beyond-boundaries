import { useState, type FormEvent } from 'react'
import { BooksArt } from '../components/Art'
import { PageMeta } from '../components/PageMeta'

export function Submit() {
  const [copied, setCopied] = useState(false)
  const [draft, setDraft] = useState('')

  function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const data = new FormData(event.currentTarget)
    const text = [
      'Opportunity note for Beyond Boundaries',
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
    try {
      await navigator.clipboard.writeText(draft)
      setCopied(true)
    } catch {
      setCopied(false)
    }
  }

  return (
    <>
      <PageMeta
        title="Submit an opportunity"
        description="Prepare a note about an opportunity. This form does not send the note, and nothing from it is stored."
        path="/submit"
      />
      <section className="border-b-[3px] border-ink bg-sun">
        <div className="mx-auto flex max-w-3xl items-center justify-between gap-4 px-4 py-10 sm:px-6">
          <div>
            <p className="stamp">Submit</p>
            <h1 className="mt-4 font-display text-4xl font-extrabold sm:text-5xl">Know an opportunity we missed?</h1>
            <p className="mt-4 text-lg font-semibold">
              Fill this form to prepare a note. The note is not sent automatically. Copy it and share it with whoever maintains the list. Please include the official page. Nothing from this form is stored.
            </p>
          </div>
          <div className="hidden sm:block">
            <BooksArt />
          </div>
        </div>
      </section>

      <div className="mx-auto max-w-3xl px-4 py-8 sm:px-6 sm:py-10">
        <form onSubmit={onSubmit} className="sticker grid gap-4 p-5 sm:p-6">
          <Field id="title" name="title" label="Opportunity name" required />
          <Field id="organiser" name="organiser" label="Organiser" required />
          <Field id="url" name="url" label="Official URL" type="url" required />
          <label className="grid gap-1 text-sm font-extrabold" htmlFor="category">
            Category
            <select id="category" name="category" className="field">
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
          <label className="grid gap-1 text-sm font-extrabold" htmlFor="notes">
            Anything we should check
            <textarea id="notes" name="notes" rows={4} className="field" />
          </label>
          <button type="submit" className="btn-ink">
            Prepare a note to copy
          </button>
        </form>

        {draft ? (
          <div className="sticker mt-6 p-5">
            <h2 className="font-extrabold">Your note is ready to copy</h2>
            <pre className="mt-3 overflow-x-auto whitespace-pre-wrap text-sm text-muted">{draft}</pre>
            <button type="button" onClick={copyDraft} className="btn-ghost mt-4 text-sm">
              {copied ? 'Copied' : 'Copy note'}
            </button>
          </div>
        ) : null}
      </div>
    </>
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
    <label className="grid gap-1 text-sm font-extrabold" htmlFor={id}>
      {label}
      <input id={id} name={name} type={type} required={required} className="field" />
    </label>
  )
}
