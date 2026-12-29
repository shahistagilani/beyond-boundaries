import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { CategoryArt, StampArt } from '../components/Art'
import { ShareButton } from '../components/ShareButton'
import { fetchOpportunity, type Opportunity } from '../lib/api'
import { deadlineState, formatDeadline, formatVerified } from '../lib/format'

export function Detail() {
  const { id } = useParams()
  const [opportunity, setOpportunity] = useState<Opportunity | null | undefined>(undefined)
  const [error, setError] = useState('')

  useEffect(() => {
    if (!id) {
      setOpportunity(null)
      return
    }
    setOpportunity(undefined)
    fetchOpportunity(id)
      .then(setOpportunity)
      .catch(() => {
        setError('This listing could not be loaded.')
        setOpportunity(null)
      })
  }, [id])

  if (opportunity === undefined) {
    return (
      <div className="mx-auto max-w-3xl px-4 py-16 sm:px-6">
        <p className="font-semibold">Loading this opportunity…</p>
      </div>
    )
  }

  if (!opportunity) {
    return (
      <div className="mx-auto max-w-3xl px-4 py-16 sm:px-6">
        <h1 className="font-display text-4xl font-extrabold">Opportunity not found</h1>
        <p className="mt-4 font-semibold text-muted">
          {error || 'That listing is not in the current catalogue, or it is no longer open.'}
        </p>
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
        <div className="mx-auto max-w-3xl px-4 py-8 sm:px-6">
          {opportunity.image_url ? (
            <img
              src={opportunity.image_url}
              alt={opportunity.image_alt || opportunity.title}
              className="mb-6 max-h-72 w-full rounded-[1.4rem] border-[3px] border-ink object-cover"
            />
          ) : (
            <div className="mb-6">
              <CategoryArt category={opportunity.category.code} title={`${opportunity.category.label} illustration`} />
            </div>
          )}
          <div className="flex items-start justify-between gap-4">
            <div>
              <Link to="/explore" className="text-sm font-extrabold underline-offset-4 hover:underline">
                Back to explore
              </Link>
              <p className="stamp mt-5">{opportunity.category.label}</p>
              <h1 className="mt-4 font-display text-4xl leading-tight font-extrabold sm:text-5xl">{opportunity.title}</h1>
              <p className="mt-3 text-lg font-bold">{opportunity.offered_by}</p>
            </div>
            <div className="hidden sm:block">
              <StampArt />
            </div>
          </div>
        </div>
      </section>

      <article className="mx-auto max-w-3xl px-4 py-8 sm:px-6 sm:py-10">
        <div className="sticker p-5 sm:p-7">
          <p className="text-lg leading-relaxed">{opportunity.summary}</p>

          <div className="mt-6 flex flex-wrap gap-3">
            <ShareButton
              title={opportunity.title}
              text={opportunity.summary ?? opportunity.title}
              path={`/opportunities/${opportunity.slug}`}
            />
            <a href={opportunity.official_url} target="_blank" rel="noopener noreferrer" className="btn-ink text-sm">
              Open official page
            </a>
          </div>

          <dl className="mt-8 grid gap-5 border-t-[3px] border-ink pt-6">
            <div>
              <dt className="font-extrabold">Who can apply</dt>
              <dd className="mt-1 text-muted">{opportunity.eligibility_notes ?? 'Check official site'}</dd>
            </div>
            <div>
              <dt className="font-extrabold">Funding</dt>
              <dd className="mt-1 text-muted">{opportunity.funding_amount ?? opportunity.funding_notes ?? 'Check official site'}</dd>
            </div>
            <div>
              <dt className="font-extrabold">Deadline</dt>
              <dd className="mt-1 text-muted">
                {formatDeadline(opportunity)}
                {state === 'closed' ? ' · This confirmed date has passed.' : ''}
                {opportunity.timeline_notes ? <span className="mt-1 block">{opportunity.timeline_notes}</span> : null}
              </dd>
            </div>
            <div>
              <dt className="font-extrabold">Level</dt>
              <dd className="mt-1 text-muted">{opportunity.education_levels ?? 'Check official site'}</dd>
            </div>
            <div>
              <dt className="font-extrabold">Location</dt>
              <dd className="mt-1 text-muted">
                {[opportunity.location_mode?.label, opportunity.city, opportunity.country].filter(Boolean).join(', ') ||
                  'Check official site'}
              </dd>
            </div>
            <div>
              <dt className="font-extrabold">Cost</dt>
              <dd className="mt-1 text-muted">{opportunity.funding_type?.label ?? 'Check official site'}</dd>
            </div>
            {opportunity.last_verified_at ? (
              <div>
                <dt className="font-extrabold">Last verified</dt>
                <dd className="mt-1 text-muted">{formatVerified(opportunity.last_verified_at)}</dd>
              </div>
            ) : null}
          </dl>
        </div>

        <p className="mt-6 rounded-[1.4rem] border-[3px] border-ink bg-mint p-5 text-sm font-semibold">
          Beyond Boundaries does not accept applications. Use the official page, and treat every date and amount as something to re-check before you apply.
        </p>
      </article>
    </>
  )
}
