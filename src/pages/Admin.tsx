import { useEffect, useState, type FormEvent } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { authClient, getAdminJwt } from '../auth'
import { fetchAdminDuplicates, fetchAdminOpportunities } from '../lib/adminApi'
import { adminTabFromSearch, takeAdminBanner, type AdminBanner, type AdminTab } from '../lib/adminQueue'
import type { Opportunity } from '../lib/api'

export function Admin() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [name, setName] = useState('')
  const [mode, setMode] = useState<'signin' | 'signup'>('signin')
  const [userEmail, setUserEmail] = useState<string | null>(null)
  const [authError, setAuthError] = useState('')
  const [searchParams, setSearchParams] = useSearchParams()
  const tab = adminTabFromSearch(searchParams.toString() ? `?${searchParams.toString()}` : '')
  const [items, setItems] = useState<Opportunity[]>([])
  const [duplicates, setDuplicates] = useState<Record<string, string[]>>({})
  const [message, setMessage] = useState('')
  const [banner, setBanner] = useState<AdminBanner | null>(null)
  const [listVersion, setListVersion] = useState(0)
  const [listLoading, setListLoading] = useState(false)

  async function refreshSession() {
    const session = await authClient.getSession()
    setUserEmail(session.data?.user?.email ?? null)
  }

  useEffect(() => {
    refreshSession().catch(() => setUserEmail(null))
  }, [])

  useEffect(() => {
    setBanner(takeAdminBanner())
  }, [tab])

  useEffect(() => {
    if (!userEmail) return
    setItems([])
    setListLoading(true)
    fetchAdminOpportunities(tab)
      .then(async (list) => {
        setItems(list.items)
        setMessage('')
        if (tab !== 'draft') {
          setDuplicates({})
          return
        }
        const entries = await Promise.all(
          list.items.map(async (item) => {
            try {
              const result = await fetchAdminDuplicates(item.id)
              return [item.id, result.items.map((match) => match.title)] as const
            } catch {
              return [item.id, []] as const
            }
          }),
        )
        setDuplicates(Object.fromEntries(entries))
      })
      .catch((error: Error) => setMessage(error.message))
      .finally(() => setListLoading(false))
  }, [userEmail, tab, listVersion])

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

  if (!userEmail) {
    return (
      <div className="mx-auto max-w-lg px-4 py-12">
        <p className="stamp">Admin</p>
        <h1 className="mt-4 font-display text-4xl font-extrabold">Sign in to review the catalogue</h1>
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
          <h1 className="mt-3 font-display text-4xl font-extrabold">Review queue</h1>
          <p className="mt-2 font-semibold text-muted">Signed in as {userEmail}. Drafts stay hidden until you approve them.</p>
        </div>
        <div className="flex flex-wrap gap-2">
          <Link className="btn-sun" to="/admin/agent">
            Open agent
          </Link>
          <Link className="btn-ink" to="/admin/new">
            New opportunity
          </Link>
          <button className="btn-ghost" type="button" onClick={onSignOut}>
            Sign out
          </button>
        </div>
      </div>

      <div className="mt-6 flex flex-wrap gap-2">
        {(['draft', 'published', 'archived'] as AdminTab[]).map((value) => (
          <button
            key={value}
            className={tab === value ? 'btn-ink' : 'btn-ghost'}
            type="button"
            aria-pressed={tab === value}
            onClick={() => {
              setSearchParams({ tab: value })
              setListVersion((current) => current + 1)
            }}
          >
            {value === 'draft' ? 'Drafts' : value === 'published' ? 'Published' : 'Archived'}
          </button>
        ))}
      </div>

      {banner ? (
        <p className="sticker mt-4 p-4 font-extrabold">
          {banner.text}
          {banner.href ? (
            <>
              {' '}
              <Link className="underline" to={banner.href}>
                {banner.linkLabel || 'View on site'}
              </Link>
            </>
          ) : null}
        </p>
      ) : null}

      {message ? (
        <p className="mt-4 font-semibold text-accent-dark">
          {message.includes('not an admin')
            ? 'You are signed in, but this account is not an admin. Ask the owner to set the Neon Auth role to admin.'
            : message}
        </p>
      ) : null}

      <div className="mt-6 grid gap-4">
        {listLoading ? <p className="font-semibold text-muted">Loading this list…</p> : null}
        {!listLoading && items.length === 0 ? <p className="font-semibold text-muted">Nothing in this list.</p> : null}
        {items.map((item) => (
          <article key={item.id} className="sticker p-4">
            <p className="stamp">{item.status.label}</p>
            <h2 className="mt-2 font-display text-2xl font-extrabold">
              <Link to={`/admin/opportunities/${item.id}?tab=${tab}`}>{item.title}</Link>
            </h2>
            <p className="mt-1 text-sm font-bold text-muted">
              {item.offered_by || 'Organiser not set'} · {item.category.label} ·{' '}
              {item.application_deadline ? `Deadline ${item.application_deadline}` : 'Deadline: check official site'}
            </p>
            <p className="text-sm font-bold text-muted">Created {new Date(item.created_at).toLocaleString()}</p>
            <a className="text-sm font-extrabold underline" href={item.official_url}>
              {item.official_url}
            </a>
            {duplicates[item.id]?.length ? (
              <p className="mt-2 font-extrabold text-accent-dark">Possible duplicate: {duplicates[item.id].join(', ')}</p>
            ) : null}
            <div className="mt-3">
              <Link className="btn-ghost text-sm" to={`/admin/opportunities/${item.id}?tab=${tab}`}>
                Open
              </Link>
            </div>
          </article>
        ))}
      </div>
    </div>
  )
}
