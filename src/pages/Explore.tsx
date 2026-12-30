import { useEffect, useMemo, useRef, useState, type FormEvent } from 'react'
import { Link, useLocation, useSearchParams } from 'react-router-dom'
import { PageMeta } from '../components/PageMeta'
import { OpportunityCard } from '../components/OpportunityCard'
import {
  fetchBrowseCounts,
  fetchLookups,
  fetchOpportunities,
  searchOpportunities,
  type BrowseCount,
  type BrowseCounts,
  type Lookups,
  type Opportunity,
} from '../lib/api'

const PAGE_SIZE = 24
const CHIP_TONES = ['bg-sun', 'bg-coral', 'bg-lilac', 'bg-mint', 'bg-paper-2']
const GUIDE_PROMPTS = ['Fully funded exchanges for Class 11', 'Online internships', 'Scholarships closing soon']

const WHO_LABELS: Record<string, string> = {
  class_8_10: 'Class 8–10',
  class_11_12: 'Class 11–12',
  college: 'College/University',
  girls: 'Girls only',
}

const DEADLINE_LABELS: Record<string, string> = {
  this_month: 'Closing this month',
  next_3_months: 'Closing in the next 3 months',
  rolling: 'Open all year or rolling',
  check_site: 'Check official site',
  closing_soon: 'Closing soon',
}

const FUNDING_LABELS: Record<string, string> = {
  fully_funded: 'Fully funded',
  partly_funded: 'Partly funded',
  free: 'Free to join',
  paid: 'Paid',
}

export function Explore() {
  const [params] = useSearchParams()
  const landing = [...params.keys()].length === 0
  if (landing) return <ExploreLanding />
  return <ExploreResults />
}

function ExploreLanding() {
  const [counts, setCounts] = useState<BrowseCounts | null>(null)
  const [countsError, setCountsError] = useState('')
  const [closingSoon, setClosingSoon] = useState<Opportunity[]>([])
  const [guideNote, setGuideNote] = useState('')

  useEffect(() => {
    fetchBrowseCounts()
      .then((body) => {
        setCounts(body)
        setCountsError('')
      })
      .catch(() => {
        setCounts(null)
        setCountsError('Browse counts could not be loaded. Try again in a moment.')
      })
    fetchOpportunities(new URLSearchParams({ page_size: '6', sort: 'deadline', deadline_window: 'closing_soon' }))
      .then((body) => setClosingSoon(body.items.slice(0, 6)))
      .catch(() => setClosingSoon([]))
  }, [])

  function onGuideSubmit(event: FormEvent) {
    event.preventDefault()
    setGuideNote('The guide is coming soon.')
  }

  return (
    <>
      <PageMeta
        title="Explore opportunities"
        description="Browse scholarships, exchanges, internships and more for students in India by kind, place, funding, who they are for, and deadline."
        path="/explore"
      />
      <section className="border-b-[3px] border-ink bg-lilac">
        <div className="mx-auto max-w-6xl px-4 py-10 sm:px-6 sm:py-12">
          <p className="stamp">Explore</p>
          <h1 className="mt-4 font-display text-4xl font-extrabold sm:text-5xl">Pick a path and see what is open</h1>
          <p className="mt-4 max-w-2xl font-semibold">
            Browse by kind, how you join, funding, who it is for, or when it closes. Each chip shows how many chances are open now.
          </p>
        </div>
      </section>

      {closingSoon.length > 0 ? (
        <section className="border-b-[3px] border-ink bg-mint">
          <div className="mx-auto max-w-6xl px-4 py-10 sm:px-6">
            <div className="flex flex-wrap items-end justify-between gap-3">
              <div>
                <p className="stamp">Featured</p>
                <h2 className="mt-3 font-display text-3xl font-extrabold sm:text-4xl">Closing soon</h2>
              </div>
              <Link
                to="/explore?deadline_window=closing_soon"
                className="inline-flex min-h-11 items-center font-extrabold underline-offset-4 hover:underline"
              >
                See all
              </Link>
            </div>
            <div className="chip-fade chip-fade-mint mt-6">
              <div className="feature-row">
                {closingSoon.map((opportunity) => (
                  <OpportunityCard key={opportunity.id} opportunity={opportunity} />
                ))}
              </div>
            </div>
          </div>
        </section>
      ) : null}

      <div className="mx-auto max-w-6xl px-4 py-8 sm:px-6 sm:py-10">
        {countsError ? <p className="sticker p-5 font-semibold text-muted">{countsError}</p> : null}
        <KindTiles items={counts?.kind} loading={!counts && !countsError} />
        <BrowseSection title="By mode" param="location_mode" items={counts?.mode} loading={!counts && !countsError} />
        <BrowseSection title="By funding" param="funding_group" items={counts?.funding} loading={!counts && !countsError} />
        <BrowseSection title="By who it’s for" param="who" items={counts?.who} loading={!counts && !countsError} />
        <BrowseSection title="By deadline" param="deadline_window" items={counts?.deadline} loading={!counts && !countsError} />

        <section className="sticker mt-10 bg-card p-5 sm:p-6" aria-labelledby="guide-heading">
          <p className="stamp">Guide</p>
          <h2 id="guide-heading" className="mt-3 font-display text-3xl font-extrabold">
            Talk to the guide
          </h2>
          <p className="mt-4 max-w-xl rounded-[1.2rem] border-[3px] border-ink bg-mint px-4 py-3 font-semibold">
            Hi. Tell me the class, the kind of chance, or a country. I will help you narrow the list. Nothing you type is saved.
          </p>
          <ul className="mt-4 flex flex-wrap gap-2" aria-label="Example questions">
            {GUIDE_PROMPTS.map((prompt) => (
              <li key={prompt}>
                <button
                  type="button"
                  className="min-h-11 rounded-full border-[3px] border-ink bg-sun px-4 py-2 text-sm font-extrabold"
                  onClick={() => setGuideNote('The guide is coming soon.')}
                >
                  {prompt}
                </button>
              </li>
            ))}
          </ul>
          <form className="mt-4 flex flex-col gap-3 sm:flex-row" onSubmit={onGuideSubmit}>
            <label className="sr-only" htmlFor="guide-input">
              Ask the guide
            </label>
            <input
              id="guide-input"
              className="field min-h-12 flex-1 rounded-full px-5"
              placeholder="Ask about a scholarship, exchange, or internship"
              disabled
            />
            <button type="submit" className="btn-ink min-h-12 px-5" disabled>
              Send
            </button>
          </form>
          <p className="mt-3 font-semibold" role="status">
            {guideNote || 'The guide is coming soon.'}
          </p>
        </section>
      </div>
    </>
  )
}

const KIND_MARKS: Record<string, string> = {
  scholarship: '₹',
  grant: '◎',
  exchange: '✈',
  fellowship: '✎',
  conference: '◉',
  mun: '⚑',
  internship: '▣',
  externship: '✚',
}

function KindTiles({ items, loading }: { items: BrowseCount[] | undefined; loading: boolean }) {
  if (!loading && (!items || items.length === 0)) return null
  return (
    <nav className="mt-2" aria-labelledby="browse-kind">
      <h2 id="browse-kind" className="font-display text-3xl font-extrabold">
        Browse by kind
      </h2>
      {loading ? (
        <div className="mt-5 grid gap-4 sm:grid-cols-2 lg:grid-cols-4" aria-hidden="true">
          {Array.from({ length: 4 }).map((_, index) => (
            <div key={index} className="sticker h-32 animate-pulse" />
          ))}
        </div>
      ) : (
        <ul className="mt-5 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {items!.map((item, index) => (
            <li key={item.code}>
              <Link
                to={`/explore?category=${encodeURIComponent(item.code)}`}
                className={`sticker sticker-hover flex min-h-32 flex-col justify-between p-4 ${CHIP_TONES[index % CHIP_TONES.length]}`}
              >
                <span className="font-display text-3xl font-extrabold" aria-hidden="true">
                  {KIND_MARKS[item.code] ?? '●'}
                </span>
                <span>
                  <span className="block font-display text-2xl font-extrabold">{item.label}</span>
                  <span className="mt-1 block text-sm font-extrabold">{item.count} open</span>
                </span>
              </Link>
            </li>
          ))}
        </ul>
      )}
    </nav>
  )
}

function BrowseSection({
  title,
  param,
  items,
  loading,
}: {
  title: string
  param: string
  items: BrowseCount[] | undefined
  loading: boolean
}) {
  const headingId = `browse-${param}`
  if (!loading && (!items || items.length === 0)) return null
  return (
    <nav className="mt-8" aria-labelledby={headingId}>
      <h2 id={headingId} className="font-display text-2xl font-extrabold">
        {title}
      </h2>
      {loading ? (
        <div className="mt-4 flex gap-3" aria-hidden="true">
          {Array.from({ length: 4 }).map((_, index) => (
            <div key={index} className="h-11 w-36 animate-pulse rounded-full border-[3px] border-ink bg-paper-2" />
          ))}
        </div>
      ) : (
        <div className="chip-fade mt-4">
          <ul className="chip-row">
            {items!.map((item, index) => (
              <li key={item.code}>
                <Link
                  to={`/explore?${param}=${encodeURIComponent(item.code)}`}
                  className={`inline-flex min-h-11 items-center rounded-full border-[3px] border-ink px-4 py-2 text-sm font-extrabold shadow-[3px_3px_0_#163583] ${CHIP_TONES[index % CHIP_TONES.length]}`}
                >
                  {item.label} · {item.count}
                </Link>
              </li>
            ))}
          </ul>
        </div>
      )}
    </nav>
  )
}

function ExploreResults() {
  const [params, setParams] = useSearchParams()
  const location = useLocation()
  const [lookups, setLookups] = useState<Lookups | null>(null)
  const [results, setResults] = useState<Opportunity[]>([])
  const [total, setTotal] = useState(0)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const restoredFor = useRef('')

  const q = params.get('q') ?? ''
  const category = params.get('category') ?? ''
  const locationMode = params.get('location_mode') ?? ''
  const fundingType = params.get('funding_type') ?? ''
  const fundingGroup = params.get('funding_group') ?? ''
  const womenOnly = params.get('women_only') ?? ''
  const who = params.get('who') ?? ''
  const deadlineWindow = params.get('deadline_window') ?? ''
  const sort = params.get('sort') ?? 'deadline'
  const page = Math.max(1, Number.parseInt(params.get('page') ?? '1', 10) || 1)

  useEffect(() => {
    fetchLookups()
      .then(setLookups)
      .catch(() => setLookups(null))
  }, [])

  useEffect(() => {
    const query = new URLSearchParams()
    if (category) query.set('category', category)
    if (locationMode) query.set('location_mode', locationMode)
    if (fundingType) query.set('funding_type', fundingType)
    if (fundingGroup) query.set('funding_group', fundingGroup)
    if (womenOnly) query.set('women_only', womenOnly)
    if (who) query.set('who', who)
    if (deadlineWindow) query.set('deadline_window', deadlineWindow)
    if (page === 1) setLoading(true)
    setError('')
    const pages = Array.from({ length: page }, (_, index) => index + 1)
    Promise.all(
      pages.map((pageNumber) => {
        const pageQuery = new URLSearchParams(query)
        pageQuery.set('page', String(pageNumber))
        pageQuery.set('page_size', String(PAGE_SIZE))
        return q.trim()
          ? searchOpportunities(new URLSearchParams({ ...Object.fromEntries(pageQuery), q: q.trim() }))
          : fetchOpportunities(new URLSearchParams({ ...Object.fromEntries(pageQuery), sort }))
      }),
    )
      .then((bodies) => {
        setResults(bodies.flatMap((body) => body.items))
        setTotal(bodies[0]?.total ?? 0)
      })
      .catch(() => {
        setResults([])
        setTotal(0)
        setError('The catalogue could not be loaded. Try again in a moment.')
      })
      .finally(() => setLoading(false))
  }, [q, category, locationMode, fundingType, fundingGroup, womenOnly, who, deadlineWindow, sort, page])

  useEffect(() => {
    if (loading) return
    const key = `bb-explore-scroll:${location.pathname}${location.search}`
    if (restoredFor.current !== key) {
      restoredFor.current = key
      const saved = sessionStorage.getItem(key)
      if (saved) {
        const top = Number(saved)
        requestAnimationFrame(() => window.scrollTo(0, top))
      }
    }
    const remember = () => sessionStorage.setItem(key, String(window.scrollY))
    window.addEventListener('scroll', remember, { passive: true })
    return () => window.removeEventListener('scroll', remember)
  }, [loading, location.pathname, location.search])

  const contextLine = loading
    ? 'Looking through the catalogue…'
    : viewContext({
        q,
        category,
        locationMode,
        fundingType,
        fundingGroup,
        womenOnly,
        who,
        deadlineWindow,
        lookups,
        count: total,
        shown: results.length,
      })

  const canLoadMore = !loading && results.length < total

  function loadMore() {
    const next = new URLSearchParams(params)
    next.set('page', String(page + 1))
    setParams(next)
  }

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
          <>
            <div className="mt-6 grid gap-5 md:grid-cols-2">
              {results.map((opportunity) => (
                <OpportunityCard key={opportunity.id} opportunity={opportunity} />
              ))}
            </div>
            <div className="mt-8 flex flex-col items-start gap-3">
              <p className="font-extrabold">
                Showing {results.length} of {headingCount}
              </p>
              {canLoadMore ? (
                <button type="button" className="btn-ink min-h-12 px-5" onClick={loadMore}>
                  Load more
                </button>
              ) : null}
            </div>
          </>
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
  fundingGroup,
  womenOnly,
  who,
  deadlineWindow,
  lookups,
  count,
  shown,
}: {
  q: string
  category: string
  locationMode: string
  fundingType: string
  fundingGroup: string
  womenOnly: string
  who: string
  deadlineWindow: string
  lookups: Lookups | null
  count: number
  shown: number
}) {
  const countLabel = shown < count ? `Showing ${shown} of ${count}` : `${count} ${count === 1 ? 'opportunity' : 'opportunities'}`
  if (q.trim()) return `Results for “${q.trim()}” · ${countLabel}`
  const parts = [
    category ? labelFor(lookups?.categories, category) : '',
    locationMode ? labelFor(lookups?.location_modes, locationMode) : '',
    fundingGroup ? (FUNDING_LABELS[fundingGroup] ?? fundingGroup) : '',
    fundingType ? labelFor(lookups?.funding_types, fundingType) : '',
    womenOnly === 'true' ? 'Women only' : '',
    who ? (WHO_LABELS[who] ?? who) : '',
    deadlineWindow ? (DEADLINE_LABELS[deadlineWindow] ?? deadlineWindow) : '',
  ].filter(Boolean)
  if (parts.length === 0) return countLabel
  return `${parts.join(' · ')} · ${countLabel}`
}
