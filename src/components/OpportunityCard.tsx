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
    <article className="sticker sticker-hover sticker-tilt flex h-full flex-col p-5">
      <div className="flex items-start justify-between gap-3">
        <p className="stamp">{categoryLabels[opportunity.category]}</p>
        <SaveButton saved={saved} onToggle={onToggle} />
      </div>
      <h2 className="mt-4 font-display text-2xl leading-tight font-extrabold tracking-tight">
        <Link to={`/opportunities/${opportunity.id}`} className="hover:underline">
          {opportunity.title}
        </Link>
      </h2>
      <p className="mt-2 text-sm font-bold text-muted">{opportunity.organiser}</p>
      <p className="mt-4 text-[0.98rem] leading-relaxed">{opportunity.eligibility}</p>
      <dl className="mt-5 grid gap-3 text-sm">
        <div>
          <dt className="font-extrabold">Funding</dt>
          <dd className="text-muted">{opportunity.funding}</dd>
        </div>
        <div>
          <dt className="font-extrabold">Deadline</dt>
          <dd className={state === 'soon' ? 'font-extrabold text-accent-dark' : 'text-muted'}>
            {formatDeadline(opportunity)}
            {state === 'closed' ? ' · Closed' : ''}
          </dd>
        </div>
        <div>
          <dt className="font-extrabold">Cost</dt>
          <dd className="text-muted">{costLabels[opportunity.cost]}</dd>
        </div>
      </dl>
      <div className="mt-auto flex flex-wrap gap-3 pt-5">
        <Link to={`/opportunities/${opportunity.id}`} className="btn-ink text-sm">
          View details
        </Link>
        <a
          href={opportunity.officialUrl}
          target="_blank"
          rel="noopener noreferrer"
          className="btn-ghost text-sm"
        >
          Official page
        </a>
      </div>
    </article>
  )
}
