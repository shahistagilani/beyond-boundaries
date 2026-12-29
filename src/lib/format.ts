import type { Opportunity } from '../data/opportunities'

export function formatDeadline(opportunity: Opportunity) {
  if (!opportunity.deadline) return 'Check official site'
  const date = new Date(`${opportunity.deadline}T00:00:00`)
  return new Intl.DateTimeFormat('en-IN', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
  }).format(date)
}

export function deadlineState(opportunity: Opportunity, today = new Date()) {
  if (!opportunity.deadline) return 'unknown' as const
  const end = new Date(`${opportunity.deadline}T23:59:59`)
  if (end < today) return 'closed' as const
  const days = Math.ceil((end.getTime() - today.getTime()) / 86_400_000)
  if (days <= 45) return 'soon' as const
  return 'later' as const
}

export function formatVerified(iso: string) {
  const date = new Date(`${iso}T00:00:00`)
  return new Intl.DateTimeFormat('en-IN', {
    day: 'numeric',
    month: 'long',
    year: 'numeric',
  }).format(date)
}
