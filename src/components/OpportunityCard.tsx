import { Link } from 'react-router-dom'
import {
  categoryLabels,
  costLabels,
  type Opportunity,
} from '../data/opportunities'
import { deadlineState, formatDeadline } from '../lib/format'
import { SaveButton } from './SaveButton'

type Props = {
  opportunity: Opportunity
  saved: boolean
  onToggle: () => void
}

export function OpportunityCard({ opportunity, saved, onToggle }: Props) {
  const state = deadlineState(opportunity)

  return (
    <article className="flex h-full flex-col rounded-3xl border border-line bg-card p-5 shadow-[0_1px_0_rgba(28,25,21,0.03)]">
      <div className="flex items-start justify-between gap-3">
        <p className="rounded-full bg-paper-2 px-3 py-1 text-xs font-semibold tracking-wide text-ink uppercase">
          {categoryLabels[opportunity.category]}
        </p>
        <SaveButton saved={saved} onToggle={onToggle} />
      </div>
      <h2 className="mt-4 font-display text-2xl leading-tight font-semibold tracking-tight">
        <Link to={`/opportunities/${opportunity.id}`} className="hover:underline">
          {opportunity.title}
        </Link>
      </h2>
      <p className="mt-2 text-sm text-muted">{opportunity.organiser}</p>
      <p className="mt-4 text-[0.98rem] leading-relaxed">{opportunity.eligibility}</p>
      <dl className="mt-5 grid gap-3 text-sm">
        <div>
          <dt className="font-semibold">Funding</dt>
          <dd className="text-muted">{opportunity.funding}</dd>
        </div>
        <div>
          <dt className="font-semibold">Deadline</dt>
          <dd className={state === 'soon' ? 'font-semibold text-accent-dark' : 'text-muted'}>
            {formatDeadline(opportunity)}
            {state === 'closed' ? ' · Closed' : ''}
          </dd>
        </div>
        <div>
          <dt className="font-semibold">Cost</dt>
          <dd className="text-muted">{costLabels[opportunity.cost]}</dd>
        </div>
      </dl>
      <div className="mt-auto flex flex-wrap gap-3 pt-5">
        <Link
          to={`/opportunities/${opportunity.id}`}
          className="inline-flex min-h-11 items-center rounded-full bg-ink px-4 text-sm font-semibold text-paper"
        >
          View details
        </Link>
        <a
          href={opportunity.officialUrl}
          target="_blank"
          rel="noopener noreferrer"
          className="inline-flex min-h-11 items-center rounded-full border border-line px-4 text-sm font-semibold"
        >
          Official page
        </a>
      </div>
    </article>
  )
}
