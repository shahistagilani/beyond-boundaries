import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { OpportunityDetailView } from '../components/OpportunityDetailView'
import { PageMeta } from '../components/PageMeta'
import { fetchOpportunity, type Opportunity } from '../lib/api'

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
        setError('This opportunity could not be loaded. Please try again in a moment.')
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
          {error || 'This opportunity is not in the current list, or it is no longer open.'}
        </p>
        <Link to="/explore" className="btn-ghost mt-6 text-sm">
          Browse opportunities
        </Link>
      </div>
    )
  }

  return (
    <>
      <PageMeta
        title={opportunity.title}
        description={opportunity.summary || `${opportunity.title} for students in India.`}
        path={`/opportunities/${opportunity.slug}`}
        jsonLd={{
          '@context': 'https://schema.org',
          '@type': 'LearningResource',
          name: opportunity.title,
          description: opportunity.summary || opportunity.title,
          url: `${window.location.origin}/opportunities/${opportunity.slug}`,
          provider: opportunity.offered_by ? { '@type': 'Organization', name: opportunity.offered_by } : undefined,
        }}
      />
      <OpportunityDetailView opportunity={opportunity} />
    </>
  )
}
