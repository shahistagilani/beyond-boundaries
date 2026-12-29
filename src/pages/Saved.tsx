import { Link } from 'react-router-dom'
import { OpportunityCard } from '../components/OpportunityCard'
import { getOpportunity } from '../data/opportunities'
import { useSaved } from '../hooks/useSaved'

export function Saved() {
  const saved = useSaved()
  const items = saved.ids.map((id) => getOpportunity(id)).filter((item) => item !== undefined)

  return (
    <div className="mx-auto max-w-6xl px-4 py-10 sm:px-6 sm:py-14">
      <h1 className="font-display text-4xl font-semibold sm:text-5xl">Saved</h1>
      <p className="mt-4 max-w-2xl text-muted">
        Saved opportunities stay in this browser. Clearing site data will remove them. No account is needed.
      </p>
      {items.length === 0 ? (
        <div className="mt-8 rounded-3xl border border-line bg-card p-6">
          <p className="text-muted">You have not saved anything yet.</p>
          <Link to="/explore" className="mt-4 inline-flex font-semibold underline">
            Explore opportunities
          </Link>
        </div>
      ) : (
        <div className="mt-8 grid gap-4 md:grid-cols-2">
          {items.map((opportunity) => (
            <OpportunityCard
              key={opportunity.id}
              opportunity={opportunity}
              saved
              onToggle={() => saved.toggle(opportunity.id)}
            />
          ))}
        </div>
      )}
    </div>
  )
}
