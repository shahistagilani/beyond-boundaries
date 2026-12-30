import { useEffect, useState, type FormEvent } from 'react'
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

type ChatMessage = {
  role: 'admin' | 'agent'
  text: string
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

export function AdminAgent() {
  const [ready, setReady] = useState(false)
  const [signedIn, setSignedIn] = useState(false)
  const [threadId, setThreadId] = useState<string | null>(null)
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [text, setText] = useState('')
  const [url, setUrl] = useState('')
  const [file, setFile] = useState<File | null>(null)
  const [pending, setPending] = useState<AgentResponse | null>(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const navigate = useNavigate()

  useEffect(() => {
    authClient
      .getSession()
      .then((session) => setSignedIn(Boolean(session.data?.user)))
      .finally(() => setReady(true))
  }, [])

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
      setMessages((current) => [...current, { role: 'agent', text: data.reply }])
      setPending(data.waiting_for_confirmation ? data : null)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'The agent request failed.')
    } finally {
      setBusy(false)
    }
  }

  async function onSubmit(event: FormEvent) {
    event.preventDefault()
    const message = text.trim()
    if (!message && !url.trim() && !file) return
    setMessages((current) => [...current, { role: 'admin', text: message || url || file?.name || 'Photo' }])
    const photo = file
    setText('')
    setUrl('')
    setFile(null)
    await send({ message, url: url.trim() || undefined }, photo)
  }

  async function decide(action: 'save_draft' | 'edit') {
    const draftId = pending?.draft?.id
    setMessages((current) => [...current, { role: 'admin', text: action === 'edit' ? 'Edit draft' : 'Save draft' }])
    await send({ action: 'save_draft', message: 'save draft' })
    if (action === 'edit' && draftId) navigate(`/admin/opportunities/${draftId}?tab=draft`)
  }

  if (!ready) return <p className="px-4 py-12 font-semibold">Loading…</p>
  if (!signedIn) return <Navigate to="/admin" replace />

  return (
    <div className="mx-auto max-w-5xl px-4 py-10 sm:px-6">
      <p className="stamp">Admin agent</p>
      <h1 className="mt-3 font-display text-4xl font-extrabold">Draft from a link or poster</h1>
      <p className="mt-2 font-semibold text-muted">
        Paste a link or notes, or upload a poster. The agent saves a draft and waits for you to confirm.
      </p>
      <p className="mt-2">
        <Link className="font-extrabold underline" to="/admin">
          Back to the catalogue desk
        </Link>
      </p>

      <div className="sticker mt-6 grid gap-3 p-4">
        {messages.length === 0 ? <p className="font-semibold text-muted">No messages yet.</p> : null}
        {messages.map((message, index) => (
          <p key={index} className={message.role === 'admin' ? 'font-extrabold' : 'font-semibold'}>
            <span className="stamp mr-2">{message.role === 'admin' ? 'You' : 'Agent'}</span>
            {message.text}
          </p>
        ))}
      </div>

      {pending && !pending.draft && pending.duplicates.length > 0 ? (
        <div className="sticker mt-4 p-4">
          <p className="font-extrabold">This entry already exists. Nothing new was saved.</p>
          <ul className="mt-2 grid gap-2">
            {pending.duplicates.map((item) => (
              <li key={item.id}>
                <Link className="font-extrabold underline" to={`/admin/opportunities/${item.id}`}>
                  Update {item.title}
                </Link>
              </li>
            ))}
          </ul>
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
        <label className="grid gap-1 text-sm font-extrabold">
          Message
          <textarea
            className="field"
            rows={3}
            value={text}
            onChange={(event) => setText(event.target.value)}
            placeholder="Paste notes, or say search, archive, or update a field"
          />
        </label>
        <label className="grid gap-1 text-sm font-extrabold">
          Link
          <input className="field" value={url} onChange={(event) => setUrl(event.target.value)} placeholder="https://" />
        </label>
        <label className="grid gap-1 text-sm font-extrabold">
          Poster photo
          <input
            type="file"
            accept="image/jpeg,image/png,image/webp,image/gif"
            onChange={(event) => setFile(event.target.files?.[0] ?? null)}
          />
        </label>
        {error ? <p className="font-semibold text-accent-dark">{error}</p> : null}
        <button className="btn-ink" type="submit" disabled={busy}>
          {busy ? 'Working…' : 'Send'}
        </button>
      </form>
    </div>
  )
}
