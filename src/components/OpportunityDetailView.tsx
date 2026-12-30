import { Link, useLocation, useNavigate } from 'react-router-dom'
import { RichText } from './RichText'
import { ShareButton } from './ShareButton'
import type { Opportunity } from '../lib/api'
import { cameFromExplore } from '../lib/exploreReturn'
import { deadlineState, formatDeadline, formatVerified } from '../lib/format'

export function OpportunityDetailView({
  opportunity,
  previewLabel,
}: {
  opportunity: Opportunity
  previewLabel?: string
}) {
  const state = deadlineState(opportunity)
  const showDescription =
    Boolean(opportunity.description) && opportunity.description !== opportunity.summary
  const applyUrl = opportunity.application_url || opportunity.official_url
  const facts = keyFacts(opportunity)
  const eligibility = ageOrClass(opportunity)

  return (
    <>
      {previewLabel ? (
        <p className="stamp mx-auto mt-4 block w-fit">{previewLabel}</p>
      ) : null}
      <section className="border-b-[3px] border-ink bg-paper-2">
        <div className="mx-auto max-w-5xl px-4 py-5 sm:px-6 sm:py-6">
          {previewLabel ? null : <DetailBackNav category={opportunity.category.label} slug={opportunity.slug} />}
          <div
            className={
              opportunity.image_url
                ? 'mt-5 grid items-start gap-5 lg:grid-cols-[minmax(0,1fr)_minmax(15rem,20rem)]'
                : 'mt-5'
            }
          >
            <div>
              <div className="flex flex-wrap items-center gap-2">
                <p className="stamp">{opportunity.category.label}</p>
                {opportunity.is_verified ? (
                  <p className="fact-chip bg-mint">
                    Verified
                    {opportunity.last_verified_at ? ` · ${formatVerifiedShort(opportunity.last_verified_at)}` : ''}
                  </p>
                ) : null}
              </div>
              <h1 className="mt-3 font-display text-4xl leading-tight font-extrabold sm:text-5xl">{opportunity.title}</h1>
              {opportunity.offered_by ? <p className="mt-2 text-lg font-bold">{opportunity.offered_by}</p> : null}
              {opportunity.offered_by_details ? (
                <p className="mt-1 font-semibold text-muted">{opportunity.offered_by_details}</p>
              ) : null}
              {opportunity.image_url ? (
                <img
                  src={opportunity.image_url}
                  alt={opportunity.image_alt || opportunity.title}
                  className="mt-4 max-h-64 w-full rounded-[1.4rem] border-[3px] border-ink object-cover lg:hidden"
                />
              ) : null}
              {facts.length > 0 ? (
                <ul className="mt-4 flex flex-wrap gap-2">
                  {facts.map((fact) => (
                    <li key={fact} className="fact-chip">
                      {fact}
                    </li>
                  ))}
                </ul>
              ) : null}
              <div className="mt-5 flex flex-col gap-3 sm:flex-row sm:flex-wrap">
                <a
                  href={applyUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="btn-accent w-full text-sm sm:w-auto"
                >
                  Apply on the official site
                </a>
                <ShareButton
                  title={opportunity.title}
                  text={opportunity.summary ?? opportunity.title}
                  path={`/opportunities/${opportunity.slug}`}
                  fullWidth
                  tone="ghost"
                />
              </div>
            </div>
            {opportunity.image_url ? (
              <img
                src={opportunity.image_url}
                alt={opportunity.image_alt || opportunity.title}
                className="hidden max-h-72 w-full rounded-[1.4rem] border-[3px] border-ink object-cover lg:block"
              />
            ) : null}
          </div>
        </div>
      </section>

      <article className="mx-auto max-w-5xl px-4 py-8 sm:px-6 sm:py-10">
        <div className="sticker p-5 sm:p-7">
          {opportunity.summary ? <p className="text-lg leading-relaxed">{opportunity.summary}</p> : null}
          {showDescription ? (
            <div className="mt-5">
              <h2 className="font-extrabold">About this opportunity</h2>
              <RichText text={opportunity.description ?? ''} className="mt-2 text-muted" />
            </div>
          ) : null}

          <dl className="mt-8 grid gap-5 border-t-[3px] border-ink pt-6">
            <DetailField label="Who can apply" value={opportunity.eligibility_notes} />
            {opportunity.eligibility_basis ? (
              <DetailField label="Selection" value={opportunity.eligibility_basis.label} />
            ) : null}
            <DetailField label="Level" value={opportunity.education_levels} />
            {opportunity.fields_of_study ? <DetailField label="Fields of study" value={opportunity.fields_of_study} /> : null}
            {eligibility ? <DetailField label="Age or class" value={eligibility} /> : null}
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
              label="Where"
              value={
                [opportunity.location_mode?.label, opportunity.city, opportunity.country].filter(Boolean).join(', ') ||
                null
              }
            />
            <DetailField label="Cost to join" value={opportunity.funding_type?.label ?? null} />
            {opportunity.tags ? <DetailField label="Tags" value={opportunity.tags} /> : null}
            {opportunity.last_verified_at ? (
              <DetailField label="Last verified" value={formatVerified(opportunity.last_verified_at)} />
            ) : null}
          </dl>
        </div>

        <p className="mt-6 rounded-[1.4rem] border-[3px] border-ink bg-mint p-5 text-sm font-semibold">
          Beyond Boundaries does not accept applications or guarantee selection. Apply on the official site, and check every date and amount there before you apply.
        </p>
      </article>
    </>
  )
}

function DetailBackNav({ category, slug }: { category: string; slug: string }) {
  const navigate = useNavigate()
  const location = useLocation()

  function goBack() {
    const historyIndex = typeof window.history.state?.idx === 'number' ? window.history.state.idx : 0
    if (cameFromExplore(slug, location.state) && historyIndex > 0) {
      navigate(-1)
      return
    }
    navigate('/explore')
  }

  return (
    <div className="flex flex-wrap items-center justify-between gap-3">
      <button type="button" className="btn-ghost min-h-12 px-4 text-sm" onClick={goBack}>
        Back to Explore
      </button>
      <nav aria-label="Breadcrumb" className="text-sm font-extrabold text-muted">
        <Link to="/explore" className="underline-offset-4 hover:underline">
          Explore
        </Link>
        <span aria-hidden="true"> / </span>
        <span>{category}</span>
      </nav>
    </div>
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

function keyFacts(opportunity: Opportunity) {
  const facts: string[] = []
  if (opportunity.is_rolling) facts.push('Deadline: Rolling')
  else if (opportunity.application_deadline) facts.push(`Deadline: ${formatDeadline(opportunity)}`)
  else facts.push('Deadline: Check official site')

  const fundingType = opportunity.funding_type?.label
  const fundingAmount = opportunity.funding_amount?.trim()
  if (fundingType && fundingAmount && fundingAmount.length <= 42) facts.push(`Funding: ${fundingType}, ${fundingAmount}`)
  else if (fundingType) facts.push(`Funding: ${fundingType}`)
  else if (fundingAmount && fundingAmount.length <= 42) facts.push(`Funding: ${fundingAmount}`)

  const place = [opportunity.location_mode?.label, opportunity.city, opportunity.country].filter(Boolean).join(', ')
  if (place) facts.push(`Where: ${place}`)

  const eligibility = ageOrClass(opportunity)
  if (eligibility) facts.push(`Eligibility: ${eligibility}`)
  return facts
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

function formatVerifiedShort(iso: string) {
  return new Intl.DateTimeFormat('en-IN', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
    timeZone: 'Asia/Kolkata',
  }).format(new Date(iso))
}
