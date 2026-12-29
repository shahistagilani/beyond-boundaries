import { Link, useParams } from 'react-router-dom'
import { SaveButton } from '../components/SaveButton'
import {
  categoryLabels,
  costLabels,
  getOpportunity,
  levelLabels,
  locationLabels,
} from '../data/opportunities'
import { useSaved } from '../hooks/useSaved'
import { deadlineState, formatDeadline, formatVerified } from '../lib/format'

export function Detail() {
  const { id } = useParams()
  const opportunity = id ? getOpportunity(id) : undefined
  const saved = useSaved()

  if (!opportunity) {
    return (
      <div className="mx-auto max-w-3xl px-4 py-16 sm:px-6">
        <h1 className="font-display text-4xl font-semibold">Opportunity not found</h1>
        <p className="mt-4 text-muted">That listing is not in the current catalogue.</p>
        <Link to="/explore" className="mt-6 inline-flex font-semibold underline">
          Back to explore
        </Link>
      </div>
    )
  }

  const state = deadlineState(opportunity)

  return (
    <article className="mx-auto max-w-3xl px-4 py-10 sm:px-6 sm:py-14">
      <Link to="/explore" className="text-sm font-semibold underline-offset-4 hover:underline">
        Back to explore
      </Link>
      <p className="mt-6 text-sm font-semibold tracking-[0.16em] text-accent-dark uppercase">
        {categoryLabels[opportunity.category]}
      </p>
      <h1 className="mt-3 font-display text-4xl leading-tight font-semibold sm:text-5xl">{opportunity.title}</h1>
      <p className="mt-3 text-lg text-muted">{opportunity.organiser}</p>
      <p className="mt-6 text-lg leading-relaxed">{opportunity.summary}</p>

      <div className="mt-8 flex flex-wrap gap-3">
        <SaveButton
          saved={saved.isSaved(opportunity.id)}
          onToggle={() => saved.toggle(opportunity.id)}
          label="Save for later"
        />
        <a
          href={opportunity.officialUrl}
          target="_blank"
          rel="noopener noreferrer"
          className="inline-flex min-h-11 items-center rounded-full bg-accent px-5 text-sm font-semibold text-white hover:bg-accent-dark"
        >
          Open official page
        </a>
      </div>

      <dl className="mt-10 grid gap-6 border-t border-line pt-8">
        <div>
          <dt className="font-semibold">Who can apply</dt>
          <dd className="mt-1 text-muted">{opportunity.eligibility}</dd>
        </div>
        <div>
          <dt className="font-semibold">Funding</dt>
          <dd className="mt-1 text-muted">{opportunity.funding}</dd>
        </div>
        <div>
          <dt className="font-semibold">Deadline</dt>
          <dd className="mt-1 text-muted">
            {formatDeadline(opportunity)}
            {state === 'closed' ? ' · This confirmed date has passed.' : ''}
            <span className="mt-1 block">{opportunity.deadlineNote}</span>
          </dd>
        </div>
        <div>
          <dt className="font-semibold">Level</dt>
          <dd className="mt-1 text-muted">{opportunity.levels.map((level) => levelLabels[level]).join(', ')}</dd>
        </div>
        <div>
          <dt className="font-semibold">Location</dt>
          <dd className="mt-1 text-muted">
            {opportunity.locations.map((location) => locationLabels[location]).join(', ')}
          </dd>
        </div>
        <div>
          <dt className="font-semibold">Cost</dt>
          <dd className="mt-1 text-muted">{costLabels[opportunity.cost]}</dd>
        </div>
        <div>
          <dt className="font-semibold">Last verified</dt>
          <dd className="mt-1 text-muted">{formatVerified(opportunity.lastVerified)}</dd>
        </div>
      </dl>

      <p className="mt-10 rounded-3xl bg-paper-2 p-5 text-sm text-muted">
        Beyond Boundaries does not accept applications. Use the official page, and treat every date and amount as something to re-check before you apply.
      </p>
    </article>
  )
}
