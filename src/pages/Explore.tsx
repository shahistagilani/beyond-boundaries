import { useEffect, useMemo, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { PageMeta } from '../components/PageMeta'
import { OpportunityCard } from '../components/OpportunityCard'
import { fetchLookups, fetchOpportunities, searchOpportunities, type Lookups, type Opportunity } from '../lib/api'

export function Explore() {
  const [params, setParams] = useSearchParams()
  const [filtersOpen, setFiltersOpen] = useState(false)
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

  function update(key: string, value: string) {
    const next = new URLSearchParams(params)
    if (!value) next.delete(key)
    else next.set(key, value)
    setParams(next, { replace: true })
  }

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
        </div>
      </section>

      <div className="mx-auto max-w-6xl px-4 py-8 sm:px-6 sm:py-10">
        <form className="sticker grid gap-3 p-4 sm:p-5" role="search" onSubmit={(event) => event.preventDefault()}>
          <label className="grid gap-2 text-sm font-extrabold" htmlFor="explore-search">
            Describe what you&apos;re looking for
            <input
              id="explore-search"
              value={q}
              onChange={(event) => update('q', event.target.value)}
              placeholder="A fully funded exchange, a Class 11 scholarship, Model UN in India…"
              className="field min-h-14 rounded-full px-5 text-base"
            />
          </label>
          <button
            type="button"
            className="inline-flex min-h-12 w-full items-center justify-center rounded-full border-[3px] border-ink bg-sun px-4 text-sm font-extrabold shadow-[4px_4px_0_#163583] md:hidden"
            aria-expanded={filtersOpen}
            aria-controls="explore-filters"
            onClick={() => setFiltersOpen((value) => !value)}
          >
            {filtersOpen ? 'Hide filters' : 'Show filters'}
          </button>
          <div
            id="explore-filters"
            className={`grid gap-3 sm:grid-cols-2 lg:grid-cols-3 ${filtersOpen ? '' : 'hidden md:grid'}`}
          >
            <FilterSelect
              id="filter-category"
              label="Category"
              value={category}
              onChange={(value) => update('category', value)}
              options={[
                { value: '', label: 'All categories' },
                ...(lookups?.categories.map((item) => ({ value: item.code, label: item.label })) ?? []),
              ]}
            />
            <FilterSelect
              id="filter-location"
              label="Location"
              value={locationMode}
              onChange={(value) => update('location_mode', value)}
              options={[
                { value: '', label: 'Any location' },
                ...(lookups?.location_modes.map((item) => ({ value: item.code, label: item.label })) ?? []),
              ]}
            />
            <FilterSelect
              id="filter-cost"
              label="Funding"
              value={fundingType}
              onChange={(value) => update('funding_type', value)}
              options={[
                { value: '', label: 'Any funding' },
                ...(lookups?.funding_types.map((item) => ({ value: item.code, label: item.label })) ?? []),
              ]}
            />
            <FilterSelect
              id="filter-women"
              label="Who can apply"
              value={womenOnly}
              onChange={(value) => update('women_only', value)}
              options={[
                { value: '', label: 'Everyone' },
                { value: 'true', label: 'Women only' },
              ]}
            />
            <FilterSelect
              id="filter-sort"
              label="Sort"
              value={sort}
              onChange={(value) => update('sort', value)}
              options={[
                { value: 'deadline', label: 'Closing soon' },
                { value: 'title', label: 'Title A to Z' },
              ]}
            />
          </div>
        </form>

        <p className="mt-6 text-sm font-extrabold" aria-live="polite">
          {loading
            ? 'Looking through the catalogue…'
            : results.length < headingCount
              ? `Showing ${results.length} of ${headingCount} opportunities`
              : `${headingCount} ${headingCount === 1 ? 'opportunity' : 'opportunities'}`}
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
            Nothing matches those filters. Clear a filter or try a broader search.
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

function FilterSelect({
  id,
  label,
  value,
  onChange,
  options,
}: {
  id: string
  label: string
  value: string
  onChange: (value: string) => void
  options: { value: string; label: string }[]
}) {
  return (
    <label className="grid gap-1 text-sm font-extrabold" htmlFor={id}>
      {label}
      <select id={id} value={value} onChange={(event) => onChange(event.target.value)} className="field">
        {options.map((option) => (
          <option key={option.value || 'all'} value={option.value}>
            {option.label}
          </option>
        ))}
      </select>
    </label>
  )
}
