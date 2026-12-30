export type AdminTab = 'draft' | 'published' | 'archived'

export type AdminBanner = {
  text: string
  href?: string
  linkLabel?: string
}

const BANNER_KEY = 'beyond-admin-banner'

export function adminTabFromSearch(search: string): AdminTab {
  const tab = new URLSearchParams(search).get('tab')
  if (tab === 'published' || tab === 'archived' || tab === 'draft') return tab
  return 'draft'
}

export function adminTabPath(tab: AdminTab) {
  return `/admin?tab=${tab}`
}

export function rememberAdminBanner(banner: AdminBanner) {
  sessionStorage.setItem(BANNER_KEY, JSON.stringify(banner))
}

export function takeAdminBanner(): AdminBanner | null {
  const raw = sessionStorage.getItem(BANNER_KEY)
  if (!raw) return null
  sessionStorage.removeItem(BANNER_KEY)
  try {
    return JSON.parse(raw) as AdminBanner
  } catch {
    return null
  }
}
