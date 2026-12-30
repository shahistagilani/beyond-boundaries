import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { OpportunityDetailView } from '../components/OpportunityDetailView'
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

  return <OpportunityDetailView opportunity={opportunity} />
}
