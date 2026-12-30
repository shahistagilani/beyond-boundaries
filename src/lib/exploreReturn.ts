const EXPLORE_FROM_KEY = 'bb-from-explore'

export function markExploreVisit(slug: string) {
  sessionStorage.setItem(EXPLORE_FROM_KEY, slug)
}

export function cameFromExplore(slug: string, state: unknown) {
  const fromState = Boolean((state as { fromExplore?: boolean } | null)?.fromExplore)
  return fromState || sessionStorage.getItem(EXPLORE_FROM_KEY) === slug
}
