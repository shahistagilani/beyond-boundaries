export type LookupValue = {
  id: string
  code: string
  label: string
  sort_order: number
  is_active: boolean
  description: string | null
  icon: string | null
}

export type Opportunity = {
  id: string
  slug: string
  title: string
  summary: string | null
  description: string | null
  offered_by: string | null
  offered_by_details: string | null
  official_url: string
  application_url: string | null
  category: LookupValue
  status: LookupValue
  women_only: boolean
  is_rolling: boolean
  is_verified: boolean
  is_open: boolean
  min_age: number | null
  max_age: number | null
  min_class: number | null
  max_class: number | null
  education_levels: string | null
  fields_of_study: string | null
  eligibility_basis: LookupValue | null
  eligibility_notes: string | null
  location_mode: LookupValue | null
  city: string | null
  country: string | null
  funding_type: LookupValue | null
  funding_amount: string | null
  funding_notes: string | null
  application_opens: string | null
  application_deadline: string | null
  program_start: string | null
  program_end: string | null
  timeline_notes: string | null
  image_url: string | null
  image_alt: string | null
  tags: string | null
  last_verified_at: string | null
  created_at: string
  updated_at: string
  deleted_at?: string | null
}

export type OpportunityList = {
  items: Opportunity[]
  total: number
  page: number
  page_size: number
}

export type Lookups = {
  categories: LookupValue[]
  statuses: LookupValue[]
  location_modes: LookupValue[]
  funding_types: LookupValue[]
  eligibility_bases: LookupValue[]
}

const API_BASE = '/api/v1'

async function getJson<T>(path: string): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`)
  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`)
  }
  return (await response.json()) as T
}

let lookupsMemory: Lookups | null = null
let lookupsInflight: Promise<Lookups> | null = null

export function fetchLookups() {
  if (lookupsMemory) return Promise.resolve(lookupsMemory)
  const cached = sessionStorage.getItem('beyond-lookups')
  if (cached) {
    lookupsMemory = JSON.parse(cached) as Lookups
    return Promise.resolve(lookupsMemory)
  }
  if (!lookupsInflight) {
    lookupsInflight = getJson<Lookups>('/lookups')
      .then((lookups) => {
        lookupsMemory = lookups
        sessionStorage.setItem('beyond-lookups', JSON.stringify(lookups))
        return lookups
      })
      .finally(() => {
        lookupsInflight = null
      })
  }
  return lookupsInflight
}

const detailCache = new Map<string, Promise<Opportunity | null>>()

export function prefetchOpportunity(slug: string) {
  if (!detailCache.has(slug)) detailCache.set(slug, fetchOpportunity(slug))
  return detailCache.get(slug)!
}

export type BrowseCount = {
  code: string
  label: string
  count: number
}

export type BrowseCounts = {
  kind: BrowseCount[]
  mode: BrowseCount[]
  funding: BrowseCount[]
  who: BrowseCount[]
  deadline: BrowseCount[]
}

export function fetchBrowseCounts() {
  return getJson<BrowseCounts>('/opportunities/counts')
}

export function fetchOpportunities(params: URLSearchParams) {
  const query = params.toString()
  return getJson<OpportunityList>(`/opportunities${query ? `?${query}` : ''}`)
}

export function searchOpportunities(params: URLSearchParams) {
  return getJson<OpportunityList & { query: string; ranking: string }>(`/opportunities/search?${params.toString()}`)
}

export async function fetchOpportunity(slug: string) {
  const pending = detailCache.get(slug)
  if (pending) return pending
  const request = fetch(`${API_BASE}/opportunities/${encodeURIComponent(slug)}`).then(async (response) => {
    if (response.status === 404) return null
    if (!response.ok) throw new Error(`Request failed: ${response.status}`)
    return (await response.json()) as Opportunity
  })
  detailCache.set(slug, request)
  return request
}
