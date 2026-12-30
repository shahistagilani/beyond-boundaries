import { getAdminJwt } from '../auth'
import type { Lookups, Opportunity, OpportunityList } from './api'

export type DuplicateMatch = Opportunity & {
  match_reasons?: string[]
  match_score?: number
}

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
    throw new Error(await readAdminError(response))
  }
  return (await response.json()) as T
}

export async function readAdminError(response: Response) {
  const text = await response.text()
  try {
    const body = JSON.parse(text) as { detail?: unknown }
    if (response.status === 403) {
      return typeof body.detail === 'string' ? body.detail : 'This account is signed in, but it is not an admin.'
    }
    if (typeof body.detail === 'string') return body.detail
    if (Array.isArray(body.detail)) {
      return body.detail
        .map((item) => (typeof item === 'object' && item && 'msg' in item ? String(item.msg) : String(item)))
        .join(' ')
    }
    return text || `Request failed: ${response.status}`
  } catch {
    return text || `Request failed: ${response.status}`
  }
}

export function fetchAdminOpportunities(status?: string) {
  const params = new URLSearchParams({
    page_size: '200',
    include_expired: 'true',
    sort: status === 'published' ? 'updated' : 'created',
  })
  if (status) params.set('status', status)
  return adminFetch<OpportunityList>(`/admin/opportunities?${params.toString()}`)
}

export function fetchAdminOpportunity(id: string) {
  return adminFetch<Opportunity>(`/admin/opportunities/${id}`)
}

export function fetchAdminDuplicates(id: string) {
  return adminFetch<{ items: DuplicateMatch[] }>(`/admin/opportunities/${id}/duplicates`)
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

export function approveAdminOpportunity(id: string) {
  return adminFetch<Opportunity>(`/admin/opportunities/${id}/approve`, { method: 'POST' })
}

export function deleteAdminOpportunity(id: string) {
  return adminFetch<Opportunity>(`/admin/opportunities/${id}`, { method: 'DELETE' })
}

export function uploadAdminImage(id: string, file: File, imageAlt: string) {
  const body = new FormData()
  body.set('file', file)
  if (imageAlt) body.set('image_alt', imageAlt)
  return adminFetch<{ image_url: string; image_alt: string | null }>(`/admin/opportunities/${id}/image`, {
    method: 'POST',
    body,
  })
}
