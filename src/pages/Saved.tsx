import { Link } from 'react-router-dom'
import { OpportunityCard } from '../components/OpportunityCard'
import { getOpportunity } from '../data/opportunities'
import { useSaved } from '../hooks/useSaved'

export function Saved() {
  const saved = useSaved()
  const items = saved.ids.map((id) => getOpportunity(id)).filter((item) => item !== undefined)

  return (
    <>
      <section className="border-b-[3px] border-ink bg-mint">
        <div className="mx-auto max-w-6xl px-4 py-10 sm:px-6">
          <p className="stamp">Your shortlist</p>
          <h1 className="mt-4 font-display text-4xl font-extrabold sm:text-5xl">Saved</h1>
          <p className="mt-4 max-w-2xl font-semibold">
            Saved opportunities stay in this browser. Clearing site data will remove them. No account is needed.
          </p>
        </div>
      </section>
      <div className="mx-auto max-w-6xl px-4 py-8 sm:px-6 sm:py-10">
        {items.length === 0 ? (
          <div className="sticker p-6">
            <p className="font-semibold text-muted">Nothing saved yet. Go find a stamp worth keeping.</p>
            <Link to="/explore" className="btn-ink mt-4 text-sm">
              Explore opportunities
            </Link>
          </div>
        ) : (
          <div className="grid gap-5 md:grid-cols-2">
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
    </>
  )
}
