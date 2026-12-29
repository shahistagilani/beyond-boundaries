import { useEffect, useState } from 'react'
import { readSavedIds, toggleSaved } from '../lib/saved'

export function useSaved() {
  const [ids, setIds] = useState<string[]>(() => readSavedIds())

  useEffect(() => {
    const sync = () => setIds(readSavedIds())
    window.addEventListener('storage', sync)
    window.addEventListener('aage-saved-change', sync)
    return () => {
      window.removeEventListener('storage', sync)
      window.removeEventListener('aage-saved-change', sync)
    }
  }, [])

  return {
    ids,
    isSaved: (id: string) => ids.includes(id),
    toggle: (id: string) => setIds(toggleSaved(id)),
  }
}
