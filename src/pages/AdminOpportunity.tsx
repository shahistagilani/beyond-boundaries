import { useEffect, useState, type FormEvent, type ReactNode } from 'react'
import { Link, Navigate, useNavigate, useParams, useSearchParams } from 'react-router-dom'
import { authClient } from '../auth'
import {
  approveAdminOpportunity,
  createAdminOpportunity,
  fetchAdminDuplicates,
  fetchAdminLookups,
  fetchAdminOpportunity,
  updateAdminOpportunity,
  uploadAdminImage,
  type DuplicateMatch,
} from '../lib/adminApi'
import { adminTabFromSearch, adminTabPath, rememberAdminBanner, type AdminTab } from '../lib/adminQueue'
import type { Lookups, Opportunity } from '../lib/api'

type FormState = {
  slug: string
  title: string
  category_code: string
  status_code: string
  official_url: string
  application_url: string
  summary: string
  description: string
  offered_by: string
  offered_by_details: string
  women_only: boolean
  is_rolling: boolean
  is_verified: boolean
  min_age: string
  max_age: string
  min_class: string
  max_class: string
  education_levels: string
  fields_of_study: string
  eligibility_basis_code: string
  eligibility_notes: string
  location_mode_code: string
  city: string
  country: string
  funding_type_code: string
  funding_amount: string
  funding_notes: string
  application_opens: string
  application_deadline: string
  program_start: string
  program_end: string
  timeline_notes: string
  image_url: string
  image_alt: string
  tags: string
  last_verified_at: string
}

const emptyForm: FormState = {
  slug: '',
  title: '',
  category_code: 'scholarship',
  status_code: 'draft',
  official_url: '',
  application_url: '',
  summary: '',
  description: '',
  offered_by: '',
  offered_by_details: '',
  women_only: false,
  is_rolling: false,
  is_verified: false,
  min_age: '',
  max_age: '',
  min_class: '',
  max_class: '',
  education_levels: '',
  fields_of_study: '',
  eligibility_basis_code: '',
  eligibility_notes: '',
  location_mode_code: '',
  city: '',
  country: 'India',
  funding_type_code: '',
  funding_amount: '',
  funding_notes: '',
  application_opens: '',
  application_deadline: '',
  program_start: '',
  program_end: '',
  timeline_notes: '',
  image_url: '',
  image_alt: '',
  tags: '',
  last_verified_at: '',
}

function fromOpportunity(item: Opportunity): FormState {
  return {
    slug: item.slug,
    title: item.title,
    category_code: item.category.code,
    status_code: item.status.code,
    official_url: item.official_url,
    application_url: item.application_url ?? '',
    summary: item.summary ?? '',
    description: item.description ?? '',
    offered_by: item.offered_by ?? '',
    offered_by_details: item.offered_by_details ?? '',
    women_only: item.women_only,
    is_rolling: item.is_rolling,
    is_verified: item.is_verified,
    min_age: item.min_age?.toString() ?? '',
    max_age: item.max_age?.toString() ?? '',
    min_class: item.min_class?.toString() ?? '',
    max_class: item.max_class?.toString() ?? '',
    education_levels: item.education_levels ?? '',
    fields_of_study: item.fields_of_study ?? '',
    eligibility_basis_code: item.eligibility_basis?.code ?? '',
    eligibility_notes: item.eligibility_notes ?? '',
    location_mode_code: item.location_mode?.code ?? '',
    city: item.city ?? '',
    country: item.country ?? '',
    funding_type_code: item.funding_type?.code ?? '',
    funding_amount: item.funding_amount ?? '',
    funding_notes: item.funding_notes ?? '',
    application_opens: item.application_opens ?? '',
    application_deadline: item.application_deadline ?? '',
    program_start: item.program_start ?? '',
    program_end: item.program_end ?? '',
    timeline_notes: item.timeline_notes ?? '',
    image_url: item.image_url ?? '',
    image_alt: item.image_alt ?? '',
    tags: item.tags ?? '',
    last_verified_at: item.last_verified_at ? item.last_verified_at.slice(0, 16) : '',
  }
}

function blankToNull(value: string) {
  const trimmed = value.trim()
  return trimmed ? trimmed : null
}

function numberOrNull(value: string) {
  return value.trim() ? Number(value) : null
}

function toPayload(form: FormState) {
  return {
    slug: form.slug.trim(),
    title: form.title.trim(),
    category_code: form.category_code,
    status_code: form.status_code || 'draft',
    official_url: form.official_url.trim(),
    application_url: blankToNull(form.application_url),
    summary: blankToNull(form.summary),
    description: blankToNull(form.description),
    offered_by: blankToNull(form.offered_by),
    offered_by_details: blankToNull(form.offered_by_details),
    women_only: form.women_only,
    is_rolling: form.is_rolling,
    is_verified: form.is_verified,
    min_age: numberOrNull(form.min_age),
    max_age: numberOrNull(form.max_age),
    min_class: numberOrNull(form.min_class),
    max_class: numberOrNull(form.max_class),
    education_levels: blankToNull(form.education_levels),
    fields_of_study: blankToNull(form.fields_of_study),
    eligibility_basis_code: blankToNull(form.eligibility_basis_code),
    eligibility_notes: blankToNull(form.eligibility_notes),
    location_mode_code: blankToNull(form.location_mode_code),
    city: blankToNull(form.city),
    country: blankToNull(form.country),
    funding_type_code: blankToNull(form.funding_type_code),
    funding_amount: blankToNull(form.funding_amount),
    funding_notes: blankToNull(form.funding_notes),
    application_opens: blankToNull(form.application_opens),
    application_deadline: blankToNull(form.application_deadline),
    program_start: blankToNull(form.program_start),
    program_end: blankToNull(form.program_end),
    timeline_notes: blankToNull(form.timeline_notes),
    image_url: blankToNull(form.image_url),
    image_alt: blankToNull(form.image_alt),
    tags: blankToNull(form.tags),
    last_verified_at: form.last_verified_at ? new Date(form.last_verified_at).toISOString() : null,
  }
}

export function AdminOpportunity() {
  const { id } = useParams()
  const navigate = useNavigate()
  const isNew = !id
  const [ready, setReady] = useState(false)
  const [signedIn, setSignedIn] = useState(false)
  const [lookups, setLookups] = useState<Lookups | null>(null)
  const [form, setForm] = useState<FormState>(emptyForm)
  const [duplicates, setDuplicates] = useState<DuplicateMatch[]>([])
  const [file, setFile] = useState<File | null>(null)
  const [searchParams] = useSearchParams()
  const [message, setMessage] = useState('')
  const [actionError, setActionError] = useState('')
  const [duplicateLink, setDuplicateLink] = useState<{ path: string; title: string } | null>(null)
  const [busy, setBusy] = useState(false)
  const [loaded, setLoaded] = useState(!id)
  const backTab: AdminTab =
    form.status_code === 'published' || form.status_code === 'archived'
      ? form.status_code
      : adminTabFromSearch(`?${searchParams.toString()}`)

  useEffect(() => {
    authClient
      .getSession()
      .then((session) => setSignedIn(Boolean(session.data?.user)))
      .finally(() => setReady(true))
  }, [])

  useEffect(() => {
    if (!signedIn) return
    const lookupsRequest = fetchAdminLookups()
    if (!id) {
      lookupsRequest.then(setLookups).catch((error: Error) => setMessage(error.message))
      return
    }
    Promise.all([lookupsRequest, fetchAdminOpportunity(id), fetchAdminDuplicates(id)])
      .then(([lookupData, item, dupes]) => {
        setLookups(lookupData)
        setForm(fromOpportunity(item))
        setDuplicates(dupes.items)
        setLoaded(true)
      })
      .catch((error: Error) => setMessage(error.message))
  }, [signedIn, id])

  function set<K extends keyof FormState>(key: K, value: FormState[K]) {
    setForm((current) => ({ ...current, [key]: value }))
  }

  async function persist() {
    const payload = toPayload(form)
    const saved = isNew ? await createAdminOpportunity({ ...payload, status_code: 'draft' }) : await updateAdminOpportunity(id!, payload)
    if (file) {
      await uploadAdminImage(saved.id, file, form.image_alt)
      setFile(null)
    }
    return saved
  }

  async function onSave(event: FormEvent) {
    event.preventDefault()
    setBusy(true)
    setMessage('')
    setActionError('')
    setDuplicateLink(null)
    try {
      const saved = await persist()
      setMessage('Saved.')
      if (isNew) navigate(`/admin/opportunities/${saved.id}`)
      else setForm(fromOpportunity(await fetchAdminOpportunity(saved.id)))
    } catch (error) {
      const conflict = error instanceof Error ? (error as Error & { conflict?: { editPath: string; title: string } }).conflict : undefined
      setMessage(error instanceof Error ? error.message : 'Save failed.')
      if (conflict) setDuplicateLink({ path: conflict.editPath, title: conflict.title })
    } finally {
      setBusy(false)
    }
  }

  async function onApprove() {
    if (!id) return
    setBusy(true)
    setActionError('')
    try {
      await persist()
      const approved = await approveAdminOpportunity(id)
      rememberAdminBanner({
        text: `Published: ${approved.title}`,
        href: `/opportunities/${approved.slug}`,
        linkLabel: 'View on site',
      })
      navigate(adminTabPath('published'))
    } catch (error) {
      setActionError(error instanceof Error ? error.message : 'Approve failed.')
    } finally {
      setBusy(false)
    }
  }

  async function onArchive() {
    if (!id) return
    setBusy(true)
    setActionError('')
    try {
      const archived = await updateAdminOpportunity(id, { status_code: 'archived' })
      rememberAdminBanner({ text: `Archived: ${archived.title}` })
      navigate(adminTabPath('archived'))
    } catch (error) {
      setActionError(error instanceof Error ? error.message : 'Archive failed.')
    } finally {
      setBusy(false)
    }
  }

  async function onUnpublish() {
    if (!id) return
    setBusy(true)
    setActionError('')
    try {
      const draft = await updateAdminOpportunity(id, { status_code: 'draft', is_verified: false })
      rememberAdminBanner({ text: `Moved back to draft: ${draft.title}` })
      navigate(adminTabPath('draft'))
    } catch (error) {
      setActionError(error instanceof Error ? error.message : 'Unpublish failed.')
    } finally {
      setBusy(false)
    }
  }

  if (!ready) return <p className="px-4 py-12 font-semibold">Loading…</p>
  if (!signedIn) return <Navigate to="/admin" replace />
  if (!loaded) {
    return (
      <div className="mx-auto max-w-4xl px-4 py-10 sm:px-6">
        <div className="sticker h-24 animate-pulse" />
        <div className="sticker mt-6 h-80 animate-pulse" />
      </div>
    )
  }

  return (
    <div className="mx-auto max-w-4xl px-4 py-10 sm:px-6">
      <p className="stamp">{isNew ? 'New opportunity' : 'Review'}</p>
      <h1 className="mt-3 font-display text-4xl font-extrabold">{isNew ? 'Enter a listing by hand' : form.title || 'Edit opportunity'}</h1>
      <p className="mt-2">
        <Link className="font-extrabold underline" to={adminTabPath(backTab)}>
          Back to the review queue
        </Link>
      </p>
      {duplicates.length > 0 ? (
        <p className="mt-4 font-extrabold text-accent-dark">
          Possible duplicates: {duplicates.map((item) => item.title).join(', ')}
        </p>
      ) : null}
      {message ? <p className="mt-3 font-semibold">{message}</p> : null}
      {duplicateLink ? (
        <p className="mt-2 font-extrabold">
          <Link className="underline" to={duplicateLink.path}>
            Open existing entry: {duplicateLink.title}
          </Link>
        </p>
      ) : null}

      <form onSubmit={onSave} className="mt-6 grid gap-6">
        <Section title="Basics">
          <Field label="Slug" value={form.slug} onChange={(value) => set('slug', value)} />
          <Field label="Title" value={form.title} onChange={(value) => set('title', value)} />
          <Select label="Category" value={form.category_code} onChange={(value) => set('category_code', value)} options={lookups?.categories ?? []} />
          <Select label="Status" value={form.status_code} onChange={(value) => set('status_code', value)} options={lookups?.statuses ?? []} />
          <Field label="Official URL" value={form.official_url} onChange={(value) => set('official_url', value)} />
          <Field label="Application URL" value={form.application_url} onChange={(value) => set('application_url', value)} />
          <Field label="Summary" value={form.summary} onChange={(value) => set('summary', value)} wide />
          <Area label="Description" value={form.description} onChange={(value) => set('description', value)} />
          <Field label="Organiser" value={form.offered_by} onChange={(value) => set('offered_by', value)} />
          <Area label="Organiser details" value={form.offered_by_details} onChange={(value) => set('offered_by_details', value)} />
          <Field label="Tags" value={form.tags} onChange={(value) => set('tags', value)} />
        </Section>

        <Section title="Eligibility">
          <Check label="Women only" checked={form.women_only} onChange={(value) => set('women_only', value)} />
          <Field label="Minimum age" value={form.min_age} onChange={(value) => set('min_age', value)} />
          <Field label="Maximum age" value={form.max_age} onChange={(value) => set('max_age', value)} />
          <Field label="Minimum class" value={form.min_class} onChange={(value) => set('min_class', value)} />
          <Field label="Maximum class" value={form.max_class} onChange={(value) => set('max_class', value)} />
          <Field label="Education levels" value={form.education_levels} onChange={(value) => set('education_levels', value)} />
          <Field label="Fields of study" value={form.fields_of_study} onChange={(value) => set('fields_of_study', value)} />
          <Select
            label="Eligibility basis"
            value={form.eligibility_basis_code}
            onChange={(value) => set('eligibility_basis_code', value)}
            options={lookups?.eligibility_bases ?? []}
            allowEmpty
          />
          <Area label="Eligibility notes" value={form.eligibility_notes} onChange={(value) => set('eligibility_notes', value)} />
        </Section>

        <Section title="Location and funding">
          <Select
            label="Location mode"
            value={form.location_mode_code}
            onChange={(value) => set('location_mode_code', value)}
            options={lookups?.location_modes ?? []}
            allowEmpty
          />
          <Field label="City" value={form.city} onChange={(value) => set('city', value)} />
          <Field label="Country" value={form.country} onChange={(value) => set('country', value)} />
          <Select
            label="Funding type"
            value={form.funding_type_code}
            onChange={(value) => set('funding_type_code', value)}
            options={lookups?.funding_types ?? []}
            allowEmpty
          />
          <Field label="Funding amount" value={form.funding_amount} onChange={(value) => set('funding_amount', value)} />
          <Area label="Funding notes" value={form.funding_notes} onChange={(value) => set('funding_notes', value)} />
        </Section>

        <Section title="Dates and timeline">
          <Check label="Rolling applications" checked={form.is_rolling} onChange={(value) => set('is_rolling', value)} />
          <Field label="Applications open" type="date" value={form.application_opens} onChange={(value) => set('application_opens', value)} />
          <Field label="Application deadline" type="date" value={form.application_deadline} onChange={(value) => set('application_deadline', value)} />
          <Field label="Programme start" type="date" value={form.program_start} onChange={(value) => set('program_start', value)} />
          <Field label="Programme end" type="date" value={form.program_end} onChange={(value) => set('program_end', value)} />
          <Area label="Timeline notes" value={form.timeline_notes} onChange={(value) => set('timeline_notes', value)} />
        </Section>

        <Section title="Image and verification">
          <Field label="Image URL" value={form.image_url} onChange={(value) => set('image_url', value)} />
          <Field label="Image alt text" value={form.image_alt} onChange={(value) => set('image_alt', value)} />
          <label className="grid gap-1 text-sm font-extrabold md:col-span-2">
            Upload image
            <input type="file" accept="image/jpeg,image/png,image/webp,image/gif" onChange={(event) => setFile(event.target.files?.[0] ?? null)} />
          </label>
          <Check label="Verified" checked={form.is_verified} onChange={(value) => set('is_verified', value)} />
          <Field
            label="Last verified at"
            type="datetime-local"
            value={form.last_verified_at}
            onChange={(value) => set('last_verified_at', value)}
          />
        </Section>

        <div className="flex flex-wrap gap-2">
          <button className="btn-ink" type="submit" disabled={busy}>
            Save changes
          </button>
          {!isNew && form.status_code !== 'published' ? (
            <button className="btn-sun" type="button" disabled={busy} onClick={onApprove}>
              Approve & publish
            </button>
          ) : null}
          {!isNew && form.status_code === 'published' ? (
            <>
              <button className="btn-sun" type="button" disabled={busy} onClick={onUnpublish}>
                Unpublish (back to draft)
              </button>
              <Link className="btn-ghost" to={`/opportunities/${form.slug}`}>
                View on site
              </Link>
            </>
          ) : null}
          {!isNew ? (
            <button className="btn-ghost" type="button" disabled={busy} onClick={onArchive}>
              Archive / Reject
            </button>
          ) : null}
        </div>
        {actionError ? <p className="font-semibold text-accent-dark">{actionError}</p> : null}
      </form>
    </div>
  )
}

function Section({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section className="sticker grid gap-3 p-5 md:grid-cols-2">
      <h2 className="font-display text-2xl font-extrabold md:col-span-2">{title}</h2>
      {children}
    </section>
  )
}

function Field({
  label,
  value,
  onChange,
  type = 'text',
  wide = false,
}: {
  label: string
  value: string
  onChange: (value: string) => void
  type?: string
  wide?: boolean
}) {
  return (
    <label className={`grid gap-1 text-sm font-extrabold ${wide ? 'md:col-span-2' : ''}`}>
      {label}
      <input className="field" type={type} value={value} onChange={(event) => onChange(event.target.value)} />
    </label>
  )
}

function Area({ label, value, onChange }: { label: string; value: string; onChange: (value: string) => void }) {
  return (
    <label className="grid gap-1 text-sm font-extrabold md:col-span-2">
      {label}
      <textarea className="field" rows={4} value={value} onChange={(event) => onChange(event.target.value)} />
    </label>
  )
}

function Check({ label, checked, onChange }: { label: string; checked: boolean; onChange: (value: boolean) => void }) {
  return (
    <label className="flex items-center gap-2 text-sm font-extrabold">
      <input type="checkbox" checked={checked} onChange={(event) => onChange(event.target.checked)} />
      {label}
    </label>
  )
}

function Select({
  label,
  value,
  onChange,
  options,
  allowEmpty = false,
}: {
  label: string
  value: string
  onChange: (value: string) => void
  options: { code: string; label: string }[]
  allowEmpty?: boolean
}) {
  return (
    <label className="grid gap-1 text-sm font-extrabold">
      {label}
      <select className="field" value={value} onChange={(event) => onChange(event.target.value)}>
        {allowEmpty ? <option value="">Not set</option> : null}
        {options.map((item) => (
          <option key={item.code} value={item.code}>
            {item.label}
          </option>
        ))}
      </select>
    </label>
  )
}
