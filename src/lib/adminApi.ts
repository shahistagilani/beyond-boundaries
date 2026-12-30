import { getAdminJwt } from '../auth'
import type { Lookups, Opportunity, OpportunityList } from './api'

async function adminFetch<T>(path: string, init: RequestInit = {}): Promise<T> {
  const token = await getAdminJwt()
  if (!token) throw new Error('Sign in to continue.')
  const headers = new Headers(init.headers)
  headers.set('Authorization', `Bearer ${token}`)
  if (init.body && !headers.has('Content-Type') && !(init.body instanceof FormData)) {
    headers.set('Content-Type', 'application/json')
  }
  const response = await fetch(`/api/v1${path}`, { ...init, headers })
  if (!response.ok) {
    const detail = await response.text()
    throw new Error(detail || `Request failed: ${response.status}`)
  }
  return (await response.json()) as T
}

export function fetchAdminOpportunities() {
  return adminFetch<OpportunityList>('/admin/opportunities?page_size=200&include_expired=true')
}

export function fetchAdminLookups() {
  return fetch('/api/v1/lookups').then(async (response) => {
    if (!response.ok) throw new Error('Could not load lookups.')
    return (await response.json()) as Lookups
  })
}

export function createAdminOpportunity(payload: Record<string, unknown>) {
  return adminFetch<Opportunity>('/admin/opportunities', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export function updateAdminOpportunity(id: string, payload: Record<string, unknown>) {
  return adminFetch<Opportunity>(`/admin/opportunities/${id}`, {
    method: 'PATCH',
    body: JSON.stringify(payload),
  })
}

export function deleteAdminOpportunity(id: string) {
  return adminFetch<Opportunity>(`/admin/opportunities/${id}`, { method: 'DELETE' })
}
