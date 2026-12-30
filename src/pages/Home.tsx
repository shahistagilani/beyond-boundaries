import { useEffect, useMemo, useState, type FormEvent } from 'react'
import { Link, useLocation, useNavigate, useSearchParams } from 'react-router-dom'
import { BooksArt, GlobeArt, HeroScene, Squiggle, StampArt } from '../components/Art'
import { OpportunityCard } from '../components/OpportunityCard'
import { Reveal } from '../components/Reveal'
import { PageMeta } from '../components/PageMeta'
import { fetchLookups, fetchOpportunities, type LookupValue, type Opportunity } from '../lib/api'
import { deadlineState } from '../lib/format'

const problems = [
  {
    n: '01',
    title: 'The good links play hide and seek',
    body: 'A scholarship sits on one ministry site, an exchange on another, and a conference on a third. Finding the real page can eat a whole evening.',
  },
  {
    n: '02',
    title: 'Deadlines do not send reminders',
    body: 'Some windows are short. Some open once a year. Miss the date, and a brilliant option quietly closes.',
  },
  {
    n: '03',
    title: 'Eligibility reads like homework',
    body: 'Age, marks, income, course and citizenship rules are often written for offices, not for a Class 12 student on a phone.',
  },
  {
    n: '04',
    title: 'Not everyone has a guide nearby',
    body: 'Counsellors help, when you have one. Beyond Boundaries puts the official starting point in one friendly list.',
  },
]

const categoryTone = ['bg-sun', 'bg-mint', 'bg-lilac', 'bg-coral', 'bg-paper-2', 'bg-sun', 'bg-mint', 'bg-lilac']

export function Home() {
  const navigate = useNavigate()
  const location = useLocation()
  const [params] = useSearchParams()
  const [query, setQuery] = useState(() => params.get('q') ?? '')
  const [categories, setCategories] = useState<LookupValue[]>([])
  const [opportunities, setOpportunities] = useState<Opportunity[]>([])
  const [loadError, setLoadError] = useState('')

  useEffect(() => {
    Promise.all([
      fetchLookups(),
      fetchOpportunities(new URLSearchParams({ page_size: '100', sort: 'deadline' })),
    ])
      .then(([lookups, body]) => {
        setCategories(lookups.categories)
        setOpportunities(body.items)
        setLoadError('')
      })
      .catch(() => {
        setCategories([])
        setOpportunities([])
        setLoadError('The catalogue could not be loaded. Try again in a moment.')
      })
  }, [])

  const closingSoon = useMemo(() => {
    return opportunities
      .filter((item) => deadlineState(item) === 'soon')
      .sort((a, b) => (a.application_deadline ?? '').localeCompare(b.application_deadline ?? ''))
      .slice(0, 3)
  }, [opportunities])

  useEffect(() => {
    const incoming = params.get('q')
    if (incoming) setQuery(incoming)
  }, [params])

  useEffect(() => {
    if (location.hash !== '#search') return
    const input = document.getElementById('home-search')
    if (!(input instanceof HTMLInputElement)) return
    input.scrollIntoView({ block: 'center' })
    input.focus()
  }, [location.hash])

  function onSearch(event: FormEvent) {
    event.preventDefault()
    const params = new URLSearchParams()
    if (query.trim()) params.set('q', query.trim())
    navigate(`/explore?${params.toString()}`)
  }

  return (
    <>
      <PageMeta
        title="Beyond Boundaries — learning opportunities for students in India"
        description="Beyond Boundaries helps students in India find scholarships, exchanges, fellowships, conferences, Model UN, internships and externships, with links to official pages."
        path="/"
      />
      <section className="relative overflow-hidden border-b-[3px] border-ink bg-coral">
        <div className="mx-auto grid max-w-6xl items-center gap-8 px-4 py-12 sm:px-6 lg:grid-cols-[1.15fr_0.85fr] lg:py-16">
          <div>
            <p className="text-sm font-extrabold tracking-[0.16em] text-ink uppercase">The world is your classroom</p>
            <p className="stamp mt-3">For students in India, ages 14 to 25</p>
            <h1 className="mt-5 max-w-3xl font-display text-[2.6rem] leading-[0.95] font-extrabold tracking-tight sm:text-6xl">
              Find the opportunity that takes you beyond boundaries.
            </h1>
            <p className="mt-5 max-w-xl text-lg font-bold sm:text-xl">
              Scholarships, exchanges, internships and more for students in India, all in one place.
            </p>
            <form id="search" onSubmit={onSearch} className="mt-8 flex max-w-2xl flex-col gap-3 sm:flex-row" role="search">
              <label className="sr-only" htmlFor="home-search">
                Describe what you&apos;re looking for
              </label>
              <input
                id="home-search"
                value={query}
                onChange={(event) => setQuery(event.target.value)}
                placeholder="Describe what you're looking for"
                className="field min-h-14 flex-1 rounded-full px-5 text-base"
              />
              <button type="submit" className="btn-accent min-h-14 px-6 text-base">
                Search
              </button>
            </form>
            {loadError ? (
              <p className="mt-4 font-semibold text-accent-dark" role="alert">
                {loadError}
              </p>
            ) : null}
            <div className="mt-6 flex flex-wrap gap-2">
              {categories.map((category) => (
                <Link
                  key={category.code}
                  to={`/explore?category=${category.code}`}
                  className="rounded-full border-[3px] border-ink bg-card px-3 py-2 text-sm font-extrabold"
                >
                  {category.label}
                </Link>
              ))}
            </div>
          </div>
          <div className="order-first lg:order-none">
            <HeroScene />
          </div>
        </div>
      </section>

      <section className="border-b-[3px] border-ink bg-sun">
        <div className="mx-auto max-w-6xl px-4 py-16 sm:px-6 sm:py-20">
          <Reveal>
            <p className="stamp">Why this is hard</p>
            <h2 className="mt-4 max-w-2xl font-display text-4xl leading-tight font-extrabold sm:text-5xl">
              Great chances exist. Finding them is the messy bit.
            </h2>
            <Squiggle className="mt-4 h-6 w-40" />
          </Reveal>
          <ol className="mt-10 grid gap-5 md:grid-cols-2">
            {problems.map((problem) => (
              <li key={problem.n} className="sticker sticker-hover sticker-tilt bg-card p-5">
                <p className="font-display text-4xl font-extrabold text-accent-dark">{problem.n}</p>
                <h3 className="mt-2 text-xl font-extrabold">{problem.title}</h3>
                <p className="mt-2 font-semibold text-muted">{problem.body}</p>
              </li>
            ))}
          </ol>
        </div>
      </section>

      <section className="border-b-[3px] border-ink bg-paper">
        <div className="mx-auto max-w-6xl px-4 py-16 sm:px-6 sm:py-20">
          <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
            <div>
              <p className="stamp">Browse by kind</p>
              <h2 className="mt-4 font-display text-4xl font-extrabold">
                {categories.length > 0 ? `${categories.length} kinds. Pick one.` : 'Pick a kind.'}
              </h2>
            </div>
            <Link to="/explore" className="font-extrabold underline-offset-4 hover:underline">
              See every opportunity
            </Link>
          </div>
          <div className="mt-10 grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
            {categories.map((category, index) => {
              const count = opportunities.filter((item) => item.category.code === category.code).length
              const countLabel = loadError ? 'Count unavailable' : `${count} listed`
              return (
                <Link
                  key={category.code}
                  to={`/explore?category=${category.code}`}
                  className={`sticker sticker-hover sticker-tilt block p-5 ${categoryTone[index]}`}
                >
                  <p className="text-sm font-extrabold">{countLabel}</p>
                  <h3 className="mt-8 font-display text-2xl font-extrabold">{category.label}</h3>
                </Link>
              )
            })}
          </div>
        </div>
      </section>

      <section className="border-b-[3px] border-ink bg-sky text-white">
        <div className="mx-auto grid max-w-6xl items-center gap-8 px-4 py-16 sm:px-6 md:grid-cols-[1fr_auto]">
          <div className="grid gap-6 md:grid-cols-3">
            {[
              ['1', 'Search', 'Describe a subject, a country, or a kind of chance.'],
              ['2', 'Filter', 'Narrow by category, place, funding, or women-only programmes.'],
              ['3', 'Apply officially', 'Share what fits, then apply only on the organiser’s site.'],
            ].map(([n, title, body]) => (
              <div key={n} className="rounded-[1.4rem] border-[3px] border-ink bg-card p-5 text-ink shadow-[6px_6px_0_#163583]">
                <p className="font-display text-4xl font-extrabold text-accent-dark">{n}</p>
                <h2 className="mt-2 text-2xl font-extrabold">{title}</h2>
                <p className="mt-2 font-semibold text-muted">{body}</p>
              </div>
            ))}
          </div>
          <div className="hidden justify-center md:flex">
            <GlobeArt />
          </div>
        </div>
      </section>

      {closingSoon.length > 0 ? (
        <section className="bg-mint">
          <div className="mx-auto max-w-6xl px-4 py-16 sm:px-6 sm:py-20">
            <div className="flex flex-wrap items-end justify-between gap-4">
              <div>
                <p className="stamp">Tick tock</p>
                <h2 className="mt-4 font-display text-4xl font-extrabold">Closing soon</h2>
                <p className="mt-3 max-w-2xl font-semibold text-muted">
                  These have a confirmed date in the next few weeks. Dates move, so open the official page before you apply.
                </p>
              </div>
              <div className="flex items-center gap-3">
                <BooksArt />
                <StampArt />
              </div>
            </div>
            <div className="mt-8 grid gap-5 lg:grid-cols-3">
              {closingSoon.map((opportunity) => (
                <OpportunityCard key={opportunity.id} opportunity={opportunity} />
              ))}
            </div>
          </div>
        </section>
      ) : null}
    </>
  )
}
