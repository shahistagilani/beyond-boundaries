import { useMemo, useState, type FormEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { OpportunityCard } from '../components/OpportunityCard'
import {
  categories,
  categoryLabels,
  opportunities,
} from '../data/opportunities'
import { useSaved } from '../hooks/useSaved'
import { deadlineState } from '../lib/format'

const problems = [
  {
    n: '01',
    title: 'The useful links are scattered',
    body: 'A scholarship lives on one ministry site, an exchange on another, and a conference on a third. Students lose hours just finding the real page.',
  },
  {
    n: '02',
    title: 'Deadlines slip past quietly',
    body: 'Many windows are short, and some open only once a year. Without one place to scan dates, a good option closes before anyone notices.',
  },
  {
    n: '03',
    title: 'Eligibility is hard to read',
    body: 'Age, marks, income, course and citizenship rules are written for administrators. It is easy to spend a weekend on a form you cannot submit.',
  },
  {
    n: '04',
    title: 'There is rarely a guide nearby',
    body: 'Not every student has a counsellor who tracks exchanges, grants and internships. Beyond Boundaries puts the official starting point in one calm list.',
  },
]

export function Home() {
  const navigate = useNavigate()
  const [query, setQuery] = useState('')
  const saved = useSaved()

  const closingSoon = useMemo(() => {
    return opportunities
      .filter((item) => deadlineState(item) === 'soon')
      .sort((a, b) => (a.deadline ?? '').localeCompare(b.deadline ?? ''))
      .slice(0, 3)
  }, [])

  function onSearch(event: FormEvent) {
    event.preventDefault()
    const params = new URLSearchParams()
    if (query.trim()) params.set('q', query.trim())
    navigate(`/explore?${params.toString()}`)
  }

  return (
    <>
      <section className="mx-auto max-w-6xl px-4 pt-14 pb-16 sm:px-6 sm:pt-20 sm:pb-24">
        <p className="text-sm font-semibold tracking-[0.16em] text-accent-dark uppercase">
          For students in India, ages 14 to 25
        </p>
        <h1 className="mt-5 max-w-4xl font-display text-[2.7rem] leading-[0.95] font-semibold tracking-tight sm:text-7xl">
          Find the next thing worth applying to.
        </h1>
        <p className="mt-6 max-w-2xl text-lg text-muted sm:text-xl">
          Scholarships, exchanges, fellowships, conferences, Model UN, internships and externships — gathered in one place, with a link to the official page.
        </p>
        <form onSubmit={onSearch} className="mt-8 flex max-w-2xl flex-col gap-3 sm:flex-row" role="search">
          <label className="sr-only" htmlFor="home-search">
            Search opportunities
          </label>
          <input
            id="home-search"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Try scholarship, Model UN, or Germany"
            className="min-h-14 flex-1 rounded-full border border-line bg-card px-5 text-base shadow-sm"
          />
          <button
            type="submit"
            className="min-h-14 rounded-full bg-accent px-6 text-base font-semibold text-white hover:bg-accent-dark"
          >
            Search
          </button>
        </form>
        <div className="mt-6 flex flex-wrap gap-2">
          {categories.map((category) => (
            <Link
              key={category}
              to={`/explore?category=${category}`}
              className="rounded-full border border-line bg-card px-3 py-2 text-sm font-semibold hover:border-ink"
            >
              {categoryLabels[category]}
            </Link>
          ))}
        </div>
      </section>

      <section className="border-y border-line bg-card">
        <div className="mx-auto max-w-6xl px-4 py-16 sm:px-6 sm:py-20">
          <p className="text-sm font-semibold tracking-[0.16em] text-muted uppercase">Why this is hard</p>
          <h2 className="mt-3 max-w-2xl font-display text-4xl leading-tight font-semibold sm:text-5xl">
            Good opportunities exist. Finding them is the messy part.
          </h2>
          <ol className="mt-12 grid gap-8 md:grid-cols-2">
            {problems.map((problem) => (
              <li key={problem.n} className="border-t border-line pt-5">
                <p className="font-display text-3xl text-accent">{problem.n}</p>
                <h3 className="mt-3 text-xl font-semibold">{problem.title}</h3>
                <p className="mt-2 text-muted">{problem.body}</p>
              </li>
            ))}
          </ol>
        </div>
      </section>

      <section className="mx-auto max-w-6xl px-4 py-16 sm:px-6 sm:py-20">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <p className="text-sm font-semibold tracking-[0.16em] text-muted uppercase">Browse by kind</p>
            <h2 className="mt-3 font-display text-4xl font-semibold">Eight ways to go further</h2>
          </div>
          <Link to="/explore" className="font-semibold underline-offset-4 hover:underline">
            See every opportunity
          </Link>
        </div>
        <div className="mt-10 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {categories.map((category) => {
            const count = opportunities.filter((item) => item.category === category).length
            return (
              <Link
                key={category}
                to={`/explore?category=${category}`}
                className="rounded-3xl border border-line bg-card p-5 hover:border-ink"
              >
                <p className="text-sm text-muted">{count} listed</p>
                <h3 className="mt-6 font-display text-2xl font-semibold">{categoryLabels[category]}</h3>
              </Link>
            )
          })}
        </div>
      </section>

      <section className="bg-ink text-paper">
        <div className="mx-auto grid max-w-6xl gap-8 px-4 py-16 sm:px-6 md:grid-cols-3">
          {[
            ['1', 'Search', 'Type a subject, a country, or a kind of opportunity.'],
            ['2', 'Filter', 'Narrow by level, place, cost and deadline.'],
            ['3', 'Apply officially', 'Save what fits, then apply only on the organiser’s site.'],
          ].map(([n, title, body]) => (
            <div key={n}>
              <p className="font-display text-4xl text-[#f0b199]">{n}</p>
              <h2 className="mt-3 text-2xl font-semibold">{title}</h2>
              <p className="mt-2 text-[#d9d0c2]">{body}</p>
            </div>
          ))}
        </div>
      </section>

      {closingSoon.length > 0 ? (
        <section className="mx-auto max-w-6xl px-4 py-16 sm:px-6 sm:py-20">
          <h2 className="font-display text-4xl font-semibold">Closing soon</h2>
          <p className="mt-3 max-w-2xl text-muted">
            These have a confirmed date in the next few weeks. Dates move, so open the official page before you apply.
          </p>
          <div className="mt-8 grid gap-4 lg:grid-cols-3">
            {closingSoon.map((opportunity) => (
              <OpportunityCard
                key={opportunity.id}
                opportunity={opportunity}
                saved={saved.isSaved(opportunity.id)}
                onToggle={() => saved.toggle(opportunity.id)}
              />
            ))}
          </div>
        </section>
      ) : null}
    </>
  )
}
