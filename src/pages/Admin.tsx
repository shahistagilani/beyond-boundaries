import { useEffect, useState, type FormEvent } from 'react'
import { authClient, getAdminJwt } from '../auth'
import {
  createAdminOpportunity,
  deleteAdminOpportunity,
  fetchAdminLookups,
  fetchAdminOpportunities,
  updateAdminOpportunity,
} from '../lib/adminApi'
import type { Lookups, Opportunity } from '../lib/api'

const emptyForm = {
  slug: '',
  title: '',
  category_code: 'scholarship',
  status_code: 'draft',
  official_url: '',
  summary: '',
  description: '',
  offered_by: '',
  eligibility_notes: '',
  funding_type_code: 'partial',
  country: 'India',
  tags: '',
}

export function Admin() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [name, setName] = useState('')
  const [mode, setMode] = useState<'signin' | 'signup'>('signin')
  const [userEmail, setUserEmail] = useState<string | null>(null)
  const [authError, setAuthError] = useState('')
  const [items, setItems] = useState<Opportunity[]>([])
  const [lookups, setLookups] = useState<Lookups | null>(null)
  const [form, setForm] = useState(emptyForm)
  const [editingId, setEditingId] = useState<string | null>(null)
  const [message, setMessage] = useState('')

  async function refreshSession() {
    const session = await authClient.getSession()
    setUserEmail(session.data?.user?.email ?? null)
  }

  useEffect(() => {
    refreshSession().catch(() => setUserEmail(null))
  }, [])

  useEffect(() => {
    if (!userEmail) return
    Promise.all([fetchAdminOpportunities(), fetchAdminLookups()])
      .then(([list, lookupData]) => {
        setItems(list.items)
        setLookups(lookupData)
        setMessage('')
      })
      .catch((error: Error) => setMessage(error.message))
  }, [userEmail])

  async function onAuth(event: FormEvent) {
    event.preventDefault()
    setAuthError('')
    const result =
      mode === 'signup'
        ? await authClient.signUp.email({ email, password, name: name || email.split('@')[0] || 'Admin' })
        : await authClient.signIn.email({ email, password })
    if (result.error) {
      setAuthError(result.error.message || 'Could not sign in.')
      return
    }
    await refreshSession()
    await getAdminJwt()
  }

  async function onGoogle() {
    await authClient.signIn.social({
      provider: 'google',
      callbackURL: `${window.location.origin}/admin`,
    })
  }

  async function onSignOut() {
    await authClient.signOut()
    setUserEmail(null)
    setItems([])
  }

  async function onSave(event: FormEvent) {
    event.preventDefault()
    try {
      if (editingId) await updateAdminOpportunity(editingId, form)
      else await createAdminOpportunity(form)
      const list = await fetchAdminOpportunities()
      setItems(list.items)
      setForm(emptyForm)
      setEditingId(null)
      setMessage('Saved.')
    } catch (error) {
      setMessage(error instanceof Error ? error.message : 'Save failed.')
    }
  }

  function startEdit(item: Opportunity) {
    setEditingId(item.id)
    setForm({
      slug: item.slug,
      title: item.title,
      category_code: item.category.code,
      status_code: item.status.code,
      official_url: item.official_url,
      summary: item.summary ?? '',
      description: item.description ?? '',
      offered_by: item.offered_by ?? '',
      eligibility_notes: item.eligibility_notes ?? '',
      funding_type_code: item.funding_type?.code ?? 'partial',
      country: item.country ?? '',
      tags: item.tags ?? '',
    })
  }

  if (!userEmail) {
    return (
      <div className="mx-auto max-w-lg px-4 py-12">
        <p className="stamp">Admin</p>
        <h1 className="mt-4 font-display text-4xl font-extrabold">Sign in to edit the catalogue</h1>
        <p className="mt-3 font-semibold text-muted">
          Signing in is not enough. An owner must make the account an admin in Neon Auth.
        </p>
        <form onSubmit={onAuth} className="sticker mt-6 grid gap-3 p-5">
          {mode === 'signup' ? (
            <label className="grid gap-1 text-sm font-extrabold">
              Name
              <input className="field" value={name} onChange={(event) => setName(event.target.value)} />
            </label>
          ) : null}
          <label className="grid gap-1 text-sm font-extrabold">
            Email
            <input className="field" type="email" value={email} onChange={(event) => setEmail(event.target.value)} required />
          </label>
          <label className="grid gap-1 text-sm font-extrabold">
            Password
            <input
              className="field"
              type="password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              required
            />
          </label>
          {authError ? <p className="font-semibold text-accent-dark">{authError}</p> : null}
          <button className="btn-ink" type="submit">
            {mode === 'signup' ? 'Create account' : 'Sign in'}
          </button>
          <button className="btn-sun" type="button" onClick={onGoogle}>
            Continue with Google
          </button>
          <button className="font-extrabold underline" type="button" onClick={() => setMode(mode === 'signup' ? 'signin' : 'signup')}>
            {mode === 'signup' ? 'Have an account? Sign in' : 'Need an account? Sign up'}
          </button>
        </form>
      </div>
    )
  }

  return (
    <div className="mx-auto max-w-6xl px-4 py-10 sm:px-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="stamp">Admin</p>
          <h1 className="mt-3 font-display text-4xl font-extrabold">Catalogue desk</h1>
          <p className="mt-2 font-semibold text-muted">Signed in as {userEmail}</p>
        </div>
        <button className="btn-ghost" type="button" onClick={onSignOut}>
          Sign out
        </button>
      </div>

      {message ? <p className="mt-4 font-semibold">{message}</p> : null}

      <form onSubmit={onSave} className="sticker mt-6 grid gap-3 p-5 md:grid-cols-2">
        <Field label="Slug" value={form.slug} onChange={(value) => setForm({ ...form, slug: value })} />
        <Field label="Title" value={form.title} onChange={(value) => setForm({ ...form, title: value })} />
        <label className="grid gap-1 text-sm font-extrabold">
          Category
          <select
            className="field"
            value={form.category_code}
            onChange={(event) => setForm({ ...form, category_code: event.target.value })}
          >
            {(lookups?.categories ?? []).map((item) => (
              <option key={item.code} value={item.code}>
                {item.label}
              </option>
            ))}
          </select>
        </label>
        <label className="grid gap-1 text-sm font-extrabold">
          Status
          <select
            className="field"
            value={form.status_code}
            onChange={(event) => setForm({ ...form, status_code: event.target.value })}
          >
            {(lookups?.statuses ?? []).map((item) => (
              <option key={item.code} value={item.code}>
                {item.label}
              </option>
            ))}
          </select>
        </label>
        <Field label="Official URL" value={form.official_url} onChange={(value) => setForm({ ...form, official_url: value })} />
        <Field label="Organiser" value={form.offered_by} onChange={(value) => setForm({ ...form, offered_by: value })} />
        <Field label="Summary" value={form.summary} onChange={(value) => setForm({ ...form, summary: value })} />
        <Field label="Country" value={form.country} onChange={(value) => setForm({ ...form, country: value })} />
        <label className="grid gap-1 text-sm font-extrabold md:col-span-2">
          Description
          <textarea
            className="field"
            rows={4}
            value={form.description}
            onChange={(event) => setForm({ ...form, description: event.target.value })}
          />
        </label>
        <div className="md:col-span-2">
          <button className="btn-ink" type="submit">
            {editingId ? 'Save changes' : 'Create draft or listing'}
          </button>
        </div>
      </form>

      <div className="mt-8 grid gap-4">
        {items.map((item) => (
          <article key={item.id} className="sticker p-4">
            <p className="stamp">{item.status.label}</p>
            <h2 className="mt-2 font-display text-2xl font-extrabold">{item.title}</h2>
            <p className="text-sm font-bold text-muted">
              {item.slug} · {item.is_open ? 'open' : 'not public'}
              {item.deleted_at ? ' · deleted' : ''}
            </p>
            <div className="mt-3 flex flex-wrap gap-2">
              <button className="btn-ghost text-sm" type="button" onClick={() => startEdit(item)}>
                Edit
              </button>
              <button
                className="btn-sun text-sm"
                type="button"
                onClick={() =>
                  updateAdminOpportunity(item.id, {
                    status_code: item.status.code === 'published' ? 'draft' : 'published',
                  }).then(() => fetchAdminOpportunities().then((list) => setItems(list.items)))
                }
              >
                {item.status.code === 'published' ? 'Unpublish' : 'Publish'}
              </button>
              <button
                className="btn-ghost text-sm"
                type="button"
                onClick={() =>
                  deleteAdminOpportunity(item.id).then(() => fetchAdminOpportunities().then((list) => setItems(list.items)))
                }
              >
                Soft delete
              </button>
            </div>
          </article>
        ))}
      </div>
    </div>
  )
}

function Field({ label, value, onChange }: { label: string; value: string; onChange: (value: string) => void }) {
  return (
    <label className="grid gap-1 text-sm font-extrabold">
      {label}
      <input className="field" value={value} onChange={(event) => onChange(event.target.value)} />
    </label>
  )
}
