import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { CategoryArt, StampArt } from '../components/Art'
import { RichText } from '../components/RichText'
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
  const showDescription =
    Boolean(opportunity.description) && opportunity.description !== opportunity.summary
  const applyUrl = opportunity.application_url || opportunity.official_url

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
              {opportunity.offered_by_details ? (
                <p className="mt-2 font-semibold text-muted">{opportunity.offered_by_details}</p>
              ) : null}
            </div>
            <div className="hidden sm:block">
              <StampArt />
            </div>
          </div>
        </div>
      </section>

      <article className="mx-auto max-w-3xl px-4 py-8 sm:px-6 sm:py-10">
        <div className="sticker p-5 sm:p-7">
          {opportunity.summary ? <p className="text-lg leading-relaxed">{opportunity.summary}</p> : null}
          {showDescription ? (
            <div className="mt-5">
              <h2 className="font-extrabold">About this opportunity</h2>
              <RichText text={opportunity.description ?? ''} className="mt-2 text-muted" />
            </div>
          ) : null}

          <div className="mt-6 flex flex-wrap gap-3">
            <ShareButton
              title={opportunity.title}
              text={opportunity.summary ?? opportunity.title}
              path={`/opportunities/${opportunity.slug}`}
            />
            <a href={opportunity.official_url} target="_blank" rel="noopener noreferrer" className="btn-ink text-sm">
              Open official page
            </a>
            {applyUrl !== opportunity.official_url ? (
              <a href={applyUrl} target="_blank" rel="noopener noreferrer" className="btn-ghost text-sm">
                Apply
              </a>
            ) : null}
          </div>

          <dl className="mt-8 grid gap-5 border-t-[3px] border-ink pt-6">
            <DetailField label="Who can apply" value={opportunity.eligibility_notes} />
            {opportunity.eligibility_basis ? (
              <DetailField label="Selection" value={opportunity.eligibility_basis.label} />
            ) : null}
            <DetailField label="Level" value={opportunity.education_levels} />
            {opportunity.fields_of_study ? <DetailField label="Fields of study" value={opportunity.fields_of_study} /> : null}
            {ageOrClass(opportunity) ? <DetailField label="Age or class" value={ageOrClass(opportunity)} /> : null}
            {opportunity.women_only ? <DetailField label="Eligibility limit" value="Women and girls only" /> : null}
            <DetailField
              label="Funding"
              value={opportunity.funding_amount ?? opportunity.funding_type?.label ?? null}
            />
            {opportunity.funding_notes && opportunity.funding_notes !== opportunity.funding_amount ? (
              <DetailField label="Funding notes" value={opportunity.funding_notes} />
            ) : null}
            <div>
              <dt className="font-extrabold">Deadline</dt>
              <dd className="mt-1 text-muted">
                {formatDeadline(opportunity)}
                {state === 'closed' ? ' · This confirmed date has passed.' : ''}
                {opportunity.timeline_notes ? <span className="mt-1 block whitespace-pre-line">{opportunity.timeline_notes}</span> : null}
              </dd>
            </div>
            {opportunity.application_opens ? (
              <DetailField label="Applications open" value={formatDate(opportunity.application_opens)} />
            ) : null}
            {opportunity.program_start || opportunity.program_end ? (
              <DetailField
                label="Programme dates"
                value={[opportunity.program_start, opportunity.program_end]
                  .filter((value): value is string => Boolean(value))
                  .map(formatDate)
                  .join(' to ')}
              />
            ) : null}
            <DetailField
              label="Location"
              value={
                [opportunity.location_mode?.label, opportunity.city, opportunity.country].filter(Boolean).join(', ') ||
                null
              }
            />
            <DetailField label="Cost" value={opportunity.funding_type?.label ?? null} />
            {opportunity.tags ? <DetailField label="Tags" value={opportunity.tags} /> : null}
            {opportunity.last_verified_at ? (
              <DetailField label="Last verified" value={formatVerified(opportunity.last_verified_at)} />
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

function DetailField({ label, value }: { label: string; value: string | null | undefined }) {
  return (
    <div>
      <dt className="font-extrabold">{label}</dt>
      <dd className="mt-1 text-muted whitespace-pre-line">{value || 'Check official site'}</dd>
    </div>
  )
}

function ageOrClass(opportunity: Opportunity) {
  const parts = []
  if (opportunity.min_age || opportunity.max_age) {
    parts.push(
      opportunity.min_age && opportunity.max_age
        ? `Ages ${opportunity.min_age} to ${opportunity.max_age}`
        : opportunity.min_age
          ? `Age ${opportunity.min_age}+`
          : `Up to age ${opportunity.max_age}`,
    )
  }
  if (opportunity.min_class || opportunity.max_class) {
    parts.push(
      opportunity.min_class && opportunity.max_class
        ? `Class ${opportunity.min_class} to ${opportunity.max_class}`
        : opportunity.min_class
          ? `Class ${opportunity.min_class}+`
          : `Up to Class ${opportunity.max_class}`,
    )
  }
  return parts.join(' · ')
}

function formatDate(iso: string) {
  return new Intl.DateTimeFormat('en-IN', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
  }).format(new Date(`${iso}T00:00:00`))
}
