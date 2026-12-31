import type { Opportunity } from './api'

export function formatDeadline(opportunity: Opportunity) {
  if (opportunity.is_rolling) return 'Open all year or rolling'
  if (!opportunity.application_deadline) return 'Check official site'
  const date = new Date(`${opportunity.application_deadline}T00:00:00`)
  return new Intl.DateTimeFormat('en-IN', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
  }).format(date)
}

export function deadlineState(opportunity: Opportunity, today = new Date()) {
  if (opportunity.is_rolling) return 'rolling' as const
  if (!opportunity.application_deadline) return 'unknown' as const
  const end = new Date(`${opportunity.application_deadline}T23:59:59+05:30`)
  if (end < today) return 'closed' as const
  const days = Math.ceil((end.getTime() - today.getTime()) / 86_400_000)
  if (days <= 45) return 'soon' as const
  return 'later' as const
}

export function formatVerified(iso: string) {
  const date = new Date(iso)
  return new Intl.DateTimeFormat('en-IN', {
    day: 'numeric',
    month: 'long',
    year: 'numeric',
    timeZone: 'Asia/Kolkata',
  }).format(date)
}

export function formatVerifiedShort(iso: string) {
  return new Intl.DateTimeFormat('en-IN', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
    timeZone: 'Asia/Kolkata',
  }).format(new Date(iso))
}
