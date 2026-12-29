import { useMemo, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { OpportunityCard } from '../components/OpportunityCard'
import {
  categories,
  categoryLabels,
  costLabels,
  costs,
  levelLabels,
  levels,
  locationLabels,
  locations,
  opportunities,
  type Category,
  type Cost,
  type Level,
  type Location,
} from '../data/opportunities'
import { useSaved } from '../hooks/useSaved'
import { deadlineState } from '../lib/format'

const deadlineFilters = [
  { value: 'any', label: 'Any deadline' },
  { value: 'soon', label: 'Closing in 45 days' },
  { value: 'dated', label: 'Has a confirmed date' },
  { value: 'unknown', label: 'Check official site' },
] as const

export function Explore() {
  const [params, setParams] = useSearchParams()
  const saved = useSaved()
  const [filtersOpen, setFiltersOpen] = useState(false)

  const q = params.get('q') ?? ''
  const category = params.get('category') ?? ''
  const level = params.get('level') ?? ''
  const location = params.get('location') ?? ''
  const cost = params.get('cost') ?? ''
  const deadline = params.get('deadline') ?? 'any'
  const sort = params.get('sort') ?? 'closing'

  function update(key: string, value: string) {
    const next = new URLSearchParams(params)
    if (!value || value === 'any') next.delete(key)
    else next.set(key, value)
    setParams(next, { replace: true })
  }

  const results = useMemo(() => {
    const query = q.trim().toLowerCase()
    const filtered = opportunities.filter((item) => {
      if (category && item.category !== category) return false
      if (level && !item.levels.includes(level as Level)) return false
      if (location && !item.locations.includes(location as Location)) return false
      if (cost && item.cost !== cost) return false
      const state = deadlineState(item)
      if (deadline === 'soon' && state !== 'soon') return false
      if (deadline === 'dated' && !item.deadline) return false
      if (deadline === 'unknown' && item.deadline) return false
      if (!query) return true
      const haystack = [
        item.title,
        item.organiser,
        item.summary,
        item.eligibility,
        categoryLabels[item.category],
      ]
        .join(' ')
        .toLowerCase()
      return haystack.includes(query)
    })

    return filtered.sort((a, b) => {
      if (sort === 'title') return a.title.localeCompare(b.title)
      const rank = (item: typeof a) => {
        const state = deadlineState(item)
        if (state === 'soon' || state === 'later') return 0
        if (state === 'unknown') return 1
        return 2
      }
      const rankDiff = rank(a) - rank(b)
      if (rankDiff !== 0) return rankDiff
      if (a.deadline && b.deadline) return a.deadline.localeCompare(b.deadline)
      return a.title.localeCompare(b.title)
    })
  }, [q, category, level, location, cost, deadline, sort])

  return (
    <>
      <section className="border-b-[3px] border-ink bg-lilac">
        <div className="mx-auto max-w-6xl px-4 py-10 sm:px-6 sm:py-12">
          <p className="stamp">Explore</p>
          <h1 className="mt-4 font-display text-4xl font-extrabold sm:text-5xl">Opportunities, minus the scavenger hunt</h1>
          <p className="mt-4 max-w-2xl font-semibold">
            {opportunities.length} real programmes open to students connected with India. If a date or amount was not confirmed, the card says so.
          </p>
        </div>
      </section>

      <div className="mx-auto max-w-6xl px-4 py-8 sm:px-6 sm:py-10">
        <form className="sticker grid gap-3 p-4 sm:p-5" role="search" onSubmit={(event) => event.preventDefault()}>
          <label className="sr-only" htmlFor="explore-search">
            Search opportunities
          </label>
          <input
            id="explore-search"
            value={q}
            onChange={(event) => update('q', event.target.value)}
            placeholder="Name, organiser or keyword"
            className="field rounded-full px-5"
          />
          <button
            type="button"
            className="inline-flex min-h-12 w-full items-center justify-center rounded-full border-[3px] border-ink bg-sun px-4 text-sm font-extrabold shadow-[4px_4px_0_#1a1430] md:hidden"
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
                ...categories.map((item) => ({ value: item, label: categoryLabels[item as Category] })),
              ]}
            />
            <FilterSelect
              id="filter-level"
              label="Level"
              value={level}
              onChange={(value) => update('level', value)}
              options={[
                { value: '', label: 'All levels' },
                ...levels.map((item) => ({ value: item, label: levelLabels[item] })),
              ]}
            />
            <FilterSelect
              id="filter-location"
              label="Location"
              value={location}
              onChange={(value) => update('location', value)}
              options={[
                { value: '', label: 'Any location' },
                ...locations.map((item) => ({ value: item, label: locationLabels[item] })),
              ]}
            />
            <FilterSelect
              id="filter-cost"
              label="Cost"
              value={cost}
              onChange={(value) => update('cost', value)}
              options={[
                { value: '', label: 'Any cost' },
                ...costs.map((item) => ({ value: item, label: costLabels[item as Cost] })),
              ]}
            />
            <FilterSelect
              id="filter-deadline"
              label="Deadline"
              value={deadline}
              onChange={(value) => update('deadline', value)}
              options={deadlineFilters.map((item) => ({ value: item.value, label: item.label }))}
            />
            <FilterSelect
              id="filter-sort"
              label="Sort"
              value={sort}
              onChange={(value) => update('sort', value)}
              options={[
                { value: 'closing', label: 'Closing soon' },
                { value: 'title', label: 'Title A to Z' },
              ]}
            />
          </div>
        </form>

        <p className="mt-6 text-sm font-extrabold" aria-live="polite">
          {results.length} {results.length === 1 ? 'opportunity' : 'opportunities'}
        </p>

        {results.length === 0 ? (
          <p className="sticker mt-6 p-6 font-semibold text-muted">
            Nothing matches those filters. Clear a filter or try a broader search.
          </p>
        ) : (
          <div className="mt-6 grid gap-5 md:grid-cols-2">
            {results.map((opportunity) => (
              <OpportunityCard
                key={opportunity.id}
                opportunity={opportunity}
                saved={saved.isSaved(opportunity.id)}
                onToggle={() => saved.toggle(opportunity.id)}
              />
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
      <select
        id={id}
        value={value}
        onChange={(event) => onChange(event.target.value)}
        className="field"
      >
        {options.map((option) => (
          <option key={option.value || 'all'} value={option.value}>
            {option.label}
          </option>
        ))}
      </select>
    </label>
  )
}
