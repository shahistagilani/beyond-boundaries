const KEY = 'aage-saved-opportunities'

export function readSavedIds(): string[] {
  try {
    const raw = localStorage.getItem(KEY)
    if (!raw) return []
    const parsed = JSON.parse(raw) as unknown
    if (!Array.isArray(parsed)) return []
    return parsed.filter((item): item is string => typeof item === 'string')
  } catch {
    return []
  }
}

export function writeSavedIds(ids: string[]) {
  localStorage.setItem(KEY, JSON.stringify(ids))
  window.dispatchEvent(new Event('aage-saved-change'))
}

export function toggleSaved(id: string) {
  const current = readSavedIds()
  const next = current.includes(id) ? current.filter((item) => item !== id) : [...current, id]
  writeSavedIds(next)
  return next
}
