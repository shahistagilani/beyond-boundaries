import { Link } from 'react-router-dom'
import { prefetchOpportunity, type Opportunity } from '../lib/api'
import { deadlineState, formatDeadline } from '../lib/format'
import { markExploreVisit } from '../lib/exploreReturn'
import { ShareButton } from './ShareButton'
import { VerifiedStamp } from './VerifiedStamp'

type Props = {
  opportunity: Opportunity
}

export function OpportunityCard({ opportunity }: Props) {
  const state = deadlineState(opportunity)

  return (
    <article
      className="sticker sticker-hover sticker-tilt relative z-0 flex h-full flex-col overflow-visible p-5 focus-within:z-20 hover:z-20"
      onMouseEnter={() => prefetchOpportunity(opportunity.slug)}
      onFocus={() => prefetchOpportunity(opportunity.slug)}
    >
      <div className="flex items-start justify-between gap-3">
        <div className="flex flex-wrap items-center gap-2">
          <p className="stamp">{opportunity.category.label}</p>
          {opportunity.is_verified ? <VerifiedStamp verifiedAt={opportunity.last_verified_at} /> : null}
        </div>
        <ShareButton
          title={opportunity.title}
          text={opportunity.summary ?? opportunity.title}
          path={`/opportunities/${opportunity.slug}`}
        />
      </div>
      <h2 className="mt-4 font-display text-2xl leading-tight font-extrabold tracking-tight">
        <Link
          to={`/opportunities/${opportunity.slug}`}
          state={{ fromExplore: true }}
          className="hover:underline"
          onClick={() => markExploreVisit(opportunity.slug)}
        >
          {opportunity.title}
        </Link>
      </h2>
      <p className="mt-2 text-sm font-bold text-muted">{opportunity.offered_by}</p>
      <p className="mt-4 text-[0.98rem] leading-relaxed">{opportunity.summary ?? opportunity.eligibility_notes}</p>
      <dl className="mt-5 grid gap-3 text-sm">
        <div>
          <dt className="font-extrabold">Funding</dt>
          <dd className="text-muted">{opportunity.funding_amount ?? opportunity.funding_type?.label ?? 'Check official site'}</dd>
        </div>
        <div>
          <dt className="font-extrabold">Deadline</dt>
          <dd className={state === 'soon' ? 'font-extrabold text-accent-dark' : 'text-muted'}>
            {formatDeadline(opportunity)}
          </dd>
        </div>
        <div>
          <dt className="font-extrabold">Where</dt>
          <dd className="text-muted">
            {[opportunity.location_mode?.label, opportunity.country].filter(Boolean).join(', ') || 'Check official site'}
          </dd>
        </div>
        <div>
          <dt className="font-extrabold">Cost to join</dt>
          <dd className="text-muted">{opportunity.funding_type?.label ?? 'Check official site'}</dd>
        </div>
      </dl>
      <div className="mt-auto flex flex-wrap gap-3 pt-5">
        <Link
          to={`/opportunities/${opportunity.slug}`}
          state={{ fromExplore: true }}
          className="btn-ink text-sm"
          onClick={() => markExploreVisit(opportunity.slug)}
        >
          See if you qualify
        </Link>
        <a
          href={opportunity.official_url}
          target="_blank"
          rel="noopener noreferrer"
          className="btn-ghost text-sm"
        >
          Open the official page
        </a>
      </div>
    </article>
  )
}
