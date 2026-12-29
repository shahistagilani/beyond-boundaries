import { Link, useParams } from 'react-router-dom'
import { StampArt } from '../components/Art'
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
        <h1 className="font-display text-4xl font-extrabold">Opportunity not found</h1>
        <p className="mt-4 font-semibold text-muted">That listing is not in the current catalogue.</p>
        <Link to="/explore" className="mt-6 inline-flex font-extrabold underline">
          Back to explore
        </Link>
      </div>
    )
  }

  const state = deadlineState(opportunity)

  return (
    <>
      <section className="border-b-[3px] border-ink bg-sun">
        <div className="mx-auto flex max-w-3xl items-start justify-between gap-4 px-4 py-10 sm:px-6">
          <div>
            <Link to="/explore" className="text-sm font-extrabold underline-offset-4 hover:underline">
              Back to explore
            </Link>
            <p className="stamp mt-5">{categoryLabels[opportunity.category]}</p>
            <h1 className="mt-4 font-display text-4xl leading-tight font-extrabold sm:text-5xl">{opportunity.title}</h1>
            <p className="mt-3 text-lg font-bold">{opportunity.organiser}</p>
          </div>
          <div className="hidden sm:block">
            <StampArt />
          </div>
        </div>
      </section>

      <article className="mx-auto max-w-3xl px-4 py-8 sm:px-6 sm:py-10">
        <div className="sticker p-5 sm:p-7">
          <p className="text-lg leading-relaxed">{opportunity.summary}</p>

          <div className="mt-6 flex flex-wrap gap-3">
            <SaveButton
              saved={saved.isSaved(opportunity.id)}
              onToggle={() => saved.toggle(opportunity.id)}
              label="Save for later"
            />
            <a
              href={opportunity.officialUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="btn-ink text-sm"
            >
              Open official page
            </a>
          </div>

          <dl className="mt-8 grid gap-5 border-t-[3px] border-ink pt-6">
            <div>
              <dt className="font-extrabold">Who can apply</dt>
              <dd className="mt-1 text-muted">{opportunity.eligibility}</dd>
            </div>
            <div>
              <dt className="font-extrabold">Funding</dt>
              <dd className="mt-1 text-muted">{opportunity.funding}</dd>
            </div>
            <div>
              <dt className="font-extrabold">Deadline</dt>
              <dd className="mt-1 text-muted">
                {formatDeadline(opportunity)}
                {state === 'closed' ? ' · This confirmed date has passed.' : ''}
                <span className="mt-1 block">{opportunity.deadlineNote}</span>
              </dd>
            </div>
            <div>
              <dt className="font-extrabold">Level</dt>
              <dd className="mt-1 text-muted">{opportunity.levels.map((level) => levelLabels[level]).join(', ')}</dd>
            </div>
            <div>
              <dt className="font-extrabold">Location</dt>
              <dd className="mt-1 text-muted">
                {opportunity.locations.map((location) => locationLabels[location]).join(', ')}
              </dd>
            </div>
            <div>
              <dt className="font-extrabold">Cost</dt>
              <dd className="mt-1 text-muted">{costLabels[opportunity.cost]}</dd>
            </div>
            <div>
              <dt className="font-extrabold">Last verified</dt>
              <dd className="mt-1 text-muted">{formatVerified(opportunity.lastVerified)}</dd>
            </div>
          </dl>
        </div>

        <p className="mt-6 rounded-[1.4rem] border-[3px] border-ink bg-mint p-5 text-sm font-semibold">
          Beyond Boundaries does not accept applications. Use the official page, and treat every date and amount as something to re-check before you apply.
        </p>
      </article>
    </>
  )
}
