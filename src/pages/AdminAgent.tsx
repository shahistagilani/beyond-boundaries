import { useEffect, useRef, useState, type FormEvent } from 'react'
import { Link, Navigate, useNavigate } from 'react-router-dom'
import { authClient, getAdminJwt } from '../auth'
import { readAdminError } from '../lib/adminApi'
import { DraftPreview } from '../components/DraftPreview'
import type { Opportunity } from '../lib/api'

type Duplicate = {
  id: string
  slug: string
  title: string
  match_reasons?: string[]
}

type AgentResponse = {
  thread_id: string
  reply: string
  draft: Opportunity | null
  duplicates: Duplicate[]
  dropped_fields?: string[]
  waiting_for_confirmation: boolean
  error?: string | null
}

const ALLOWED_PHOTO_TYPES = ['image/jpeg', 'image/png', 'image/webp', 'image/gif']
const MAX_PHOTO_BYTES = 4 * 1024 * 1024

export function AdminAgent() {
  const [ready, setReady] = useState(false)
  const [signedIn, setSignedIn] = useState(false)
  const [threadId, setThreadId] = useState<string | null>(null)
  const [latestReply, setLatestReply] = useState('')
  const [text, setText] = useState('')
  const [url, setUrl] = useState('')
  const [file, setFile] = useState<File | null>(null)
  const [previewUrl, setPreviewUrl] = useState('')
  const [pending, setPending] = useState<AgentResponse | null>(null)
  const [busy, setBusy] = useState(false)
  const [busyLabel, setBusyLabel] = useState('Drafty is working…')
  const [error, setError] = useState('')
  const fileInput = useRef<HTMLInputElement>(null)
  const navigate = useNavigate()

  useEffect(() => {
    authClient
      .getSession()
      .then((session) => setSignedIn(Boolean(session.data?.user)))
      .finally(() => setReady(true))
  }, [])

  useEffect(() => {
    if (!file) {
      setPreviewUrl('')
      return
    }
    const next = URL.createObjectURL(file)
    setPreviewUrl(next)
    return () => URL.revokeObjectURL(next)
  }, [file])

  async function send(body: Record<string, unknown>, photo?: File | null) {
    const token = await getAdminJwt()
    if (!token) throw new Error('Sign in to continue.')
    setBusy(true)
    setError('')
    try {
      let response: Response
      if (photo) {
        const form = new FormData()
        form.set('message', String(body.message ?? ''))
        if (body.url) form.set('url', String(body.url))
        if (threadId) form.set('thread_id', threadId)
        form.set('file', photo)
        response = await fetch('/api/v1/admin/agent/chat-with-photo', {
          method: 'POST',
          headers: { Authorization: `Bearer ${token}` },
          body: form,
        })
      } else {
        response = await fetch('/api/v1/admin/agent/chat', {
          method: 'POST',
          headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
          body: JSON.stringify({ ...body, thread_id: threadId }),
        })
      }
      if (!response.ok) throw new Error(await readAdminError(response))
      const data = (await response.json()) as AgentResponse
      setThreadId(data.thread_id)
      setLatestReply(data.reply)
      setPending(data.waiting_for_confirmation ? data : data.duplicates.length > 0 ? data : null)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Drafty could not finish that request.')
    } finally {
      setBusy(false)
    }
  }

  function choosePhoto(next: File | null) {
    if (!next) {
      setFile(null)
      return
    }
    if (!ALLOWED_PHOTO_TYPES.includes(next.type)) {
      setError('Upload a JPEG, PNG, WebP, or GIF image.')
      return
    }
    if (next.size > MAX_PHOTO_BYTES) {
      setError('Images must be 4 MB or smaller.')
      return
    }
    setError('')
    setFile(next)
  }

  async function onSubmit(event: FormEvent) {
    event.preventDefault()
    const message = text.trim()
    if (!message && !url.trim() && !file) return
    const photo = file
    setBusyLabel(url.trim() ? 'Drafty is reading the page…' : photo ? 'Drafty is reading the poster…' : 'Drafty is reading your notes…')
    setText('')
    setUrl('')
    setFile(null)
    await send({ message, url: url.trim() || undefined }, photo)
  }

  async function decide(action: 'save_draft' | 'edit') {
    const draftId = pending?.draft?.id
    setBusyLabel(action === 'edit' ? 'Drafty is opening the draft…' : 'Drafty is saving the draft…')
    await send({ action: 'save_draft', message: 'save draft' })
    if (action === 'edit' && draftId) navigate(`/admin/opportunities/${draftId}?tab=draft`)
  }

  if (!ready) return <p className="px-4 py-12 font-semibold">Loading Drafty…</p>
  if (!signedIn) return <Navigate to="/admin" replace />

  const duplicates = pending?.duplicates ?? []

  return (
    <div className="mx-auto max-w-5xl px-4 py-10 sm:px-6">
      <p className="stamp">Drafty</p>
      <h1 className="mt-3 font-display text-4xl font-extrabold">Hey, I'm Drafty, your agent.</h1>
      <p className="mt-2 font-semibold text-muted">
        I can help you draft opportunity submissions. Give me a link, a poster image or some notes, and I'll do the rest.
      </p>
      <p className="mt-2">
        <Link className="font-extrabold underline" to="/admin">
          Back to Review Queue
        </Link>
      </p>

      {latestReply ? (
        <div className="sticker mt-6 p-4" role="status">
          <p className="stamp">Drafty</p>
          <p className="mt-2 font-semibold">{latestReply}</p>
          {duplicates.length > 0 ? (
            <ul className="mt-2 grid gap-2">
              {duplicates.map((item) => (
                <li key={item.id}>
                  <Link className="font-extrabold underline" to={`/admin/opportunities/${item.id}`}>
                    Open existing entry: {item.title}
                  </Link>
                </li>
              ))}
            </ul>
          ) : null}
        </div>
      ) : null}

      {pending?.draft ? (
        <DraftPreview
          draft={pending.draft}
          duplicates={pending.duplicates}
          droppedFields={pending.dropped_fields ?? []}
          busy={busy}
          onSave={() => decide('save_draft')}
          onEdit={() => decide('edit')}
        />
      ) : null}

      <form onSubmit={onSubmit} className="sticker mt-4 grid gap-3 p-4">
        <label className="grid gap-1 text-base font-extrabold" htmlFor="drafty-link">
          Official link (best source)
          <span className="text-sm font-semibold text-muted">Paste the official page. Drafty reads it first.</span>
          <input
            id="drafty-link"
            className="field min-h-14 text-base"
            value={url}
            onChange={(event) => setUrl(event.target.value)}
            placeholder="https://"
            inputMode="url"
          />
        </label>
        <label className="grid gap-1 text-sm font-extrabold" htmlFor="drafty-notes">
          Notes (optional)
          <span className="font-semibold text-muted">Add anything the page doesn't say, or paste text if there's no link.</span>
          <textarea
            id="drafty-notes"
            className="field"
            rows={3}
            value={text}
            onChange={(event) => setText(event.target.value)}
            placeholder="Optional extra context"
          />
        </label>
        <div>
          <input
            ref={fileInput}
            id="drafty-photo"
            className="sr-only"
            type="file"
            accept="image/jpeg,image/png,image/webp,image/gif,image/*"
            onChange={(event) => {
              choosePhoto(event.target.files?.[0] ?? null)
              event.target.value = ''
            }}
          />
          <button
            className="btn-ghost min-h-12 px-4"
            type="button"
            onClick={() => fileInput.current?.click()}
          >
            <span aria-hidden="true" className="mr-2">
              ▣
            </span>
            Upload poster photo
          </button>
          <p className="mt-2 text-sm font-semibold text-muted">Or upload a poster if you do not have a link.</p>
          {file && previewUrl ? (
            <div className="mt-3 flex items-center gap-3">
              <img src={previewUrl} alt="" className="h-14 w-14 rounded-xl border-[3px] border-ink object-cover" />
              <p className="min-w-0 flex-1 truncate text-sm font-extrabold">{file.name}</p>
              <button
                className="inline-flex min-h-11 min-w-11 items-center justify-center rounded-full border-[3px] border-ink bg-card font-extrabold"
                type="button"
                aria-label={`Remove ${file.name}`}
                onClick={() => setFile(null)}
              >
                ×
              </button>
            </div>
          ) : null}
        </div>
        {error ? (
          <p className="font-semibold text-accent-dark" role="alert">
            {error}
          </p>
        ) : null}
        {busy ? (
          <p className="font-semibold" role="status">
            {busyLabel}
          </p>
        ) : null}
        <button className="btn-ink" type="submit" disabled={busy}>
          {busy ? busyLabel : 'Ask Drafty'}
        </button>
      </form>
    </div>
  )
}
