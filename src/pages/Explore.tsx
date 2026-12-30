import { useEffect, useMemo, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { PageMeta } from '../components/PageMeta'
import { OpportunityCard } from '../components/OpportunityCard'
import { fetchLookups, fetchOpportunities, searchOpportunities, type Lookups, type Opportunity } from '../lib/api'

export function Explore() {
  const [params] = useSearchParams()
  const [lookups, setLookups] = useState<Lookups | null>(null)
  const [results, setResults] = useState<Opportunity[]>([])
  const [total, setTotal] = useState(0)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const q = params.get('q') ?? ''
  const category = params.get('category') ?? ''
  const locationMode = params.get('location_mode') ?? ''
  const fundingType = params.get('funding_type') ?? ''
  const womenOnly = params.get('women_only') ?? ''
  const sort = params.get('sort') ?? 'deadline'

  useEffect(() => {
    fetchLookups()
      .then(setLookups)
      .catch(() => setLookups(null))
  }, [])

  useEffect(() => {
    const query = new URLSearchParams()
    query.set('page_size', '100')
    if (category) query.set('category', category)
    if (locationMode) query.set('location_mode', locationMode)
    if (fundingType) query.set('funding_type', fundingType)
    if (womenOnly) query.set('women_only', womenOnly)
    setLoading(true)
    setError('')
    const request = q.trim()
      ? searchOpportunities(new URLSearchParams({ ...Object.fromEntries(query), q: q.trim() }))
      : fetchOpportunities(new URLSearchParams({ ...Object.fromEntries(query), sort }))
    request
      .then((body) => {
        setResults(body.items)
        setTotal(body.total)
      })
      .catch(() => {
        setResults([])
        setTotal(0)
        setError('The catalogue could not be loaded. Try again in a moment.')
      })
      .finally(() => setLoading(false))
  }, [q, category, locationMode, fundingType, womenOnly, sort])

  const headingCount = useMemo(() => total, [total])
  const contextLine = loading
    ? 'Looking through the catalogue…'
    : viewContext({
        q,
        category,
        locationMode,
        fundingType,
        womenOnly,
        lookups,
        count: headingCount,
        shown: results.length,
      })

  return (
    <>
      <PageMeta
        title="Explore opportunities"
        description="Search and filter scholarships, exchanges, internships and more for students in India."
        path="/explore"
      />
      <section className="border-b-[3px] border-ink bg-lilac">
        <div className="mx-auto max-w-6xl px-4 py-10 sm:px-6 sm:py-12">
          <p className="stamp">Explore</p>
          <h1 className="mt-4 font-display text-4xl font-extrabold sm:text-5xl">Opportunities, minus the scavenger hunt</h1>
          <p className="mt-4 max-w-2xl font-semibold">
            Describe what you are looking for, or use a few simple filters. If a date or amount was not confirmed, the card says so.
          </p>
          <Link
            to={q.trim() ? `/?q=${encodeURIComponent(q.trim())}#search` : '/#search'}
            className="btn-ink mt-6 min-h-12 w-full px-5 sm:w-auto"
          >
            Back to search
          </Link>
        </div>
      </section>

      <div className="mx-auto max-w-6xl px-4 py-8 sm:px-6 sm:py-10">
        <p className="text-sm font-extrabold" aria-live="polite">
          {contextLine}
          {!loading && q.trim() ? ' · Search ranks by match, so sort is not applied.' : ''}
        </p>

        {error ? (
          <p className="sticker mt-6 p-6 font-semibold text-muted">{error}</p>
        ) : loading ? (
          <div className="mt-6 grid gap-5 md:grid-cols-2" aria-hidden="true">
            {Array.from({ length: 4 }).map((_, index) => (
              <div key={index} className="sticker h-56 animate-pulse p-5" />
            ))}
          </div>
        ) : results.length === 0 ? (
          <p className="sticker mt-6 p-6 font-semibold text-muted">
            Nothing matches this view. Start a new search from the home page.
          </p>
        ) : (
          <div className="mt-6 grid gap-5 md:grid-cols-2">
            {results.map((opportunity) => (
              <OpportunityCard key={opportunity.id} opportunity={opportunity} />
            ))}
          </div>
        )}
      </div>
    </>
  )
}

function labelFor(rows: { code: string; label: string }[] | undefined, code: string) {
  return rows?.find((row) => row.code === code)?.label ?? code
}

function viewContext({
  q,
  category,
  locationMode,
  fundingType,
  womenOnly,
  lookups,
  count,
  shown,
}: {
  q: string
  category: string
  locationMode: string
  fundingType: string
  womenOnly: string
  lookups: Lookups | null
  count: number
  shown: number
}) {
  const countLabel =
    shown < count ? `Showing ${shown} of ${count} opportunities` : `${count} ${count === 1 ? 'opportunity' : 'opportunities'}`
  if (q.trim()) return `Results for “${q.trim()}” · ${countLabel}`
  const parts = [
    category ? labelFor(lookups?.categories, category) : '',
    locationMode ? labelFor(lookups?.location_modes, locationMode) : '',
    fundingType ? labelFor(lookups?.funding_types, fundingType) : '',
    womenOnly === 'true' ? 'Women only' : '',
  ].filter(Boolean)
  if (parts.length === 0) return countLabel
  return `${parts.join(' · ')} · ${countLabel}`
}
