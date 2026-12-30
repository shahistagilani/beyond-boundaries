import { useEffect } from 'react'

const SITE = 'Beyond Boundaries'

export function PageMeta({
  title,
  description,
  path,
  jsonLd,
}: {
  title: string
  description: string
  path: string
  jsonLd?: Record<string, unknown>
}) {
  useEffect(() => {
    const origin = window.location.origin
    const url = `${origin}${path}`
    const image = `${origin}/og.jpg`
    document.title = title.includes(SITE) ? title : `${title} · ${SITE}`

    setMeta('name', 'description', description)
    setMeta('property', 'og:title', document.title)
    setMeta('property', 'og:description', description)
    setMeta('property', 'og:url', url)
    setMeta('property', 'og:type', path.startsWith('/opportunities/') ? 'article' : 'website')
    setMeta('property', 'og:image', image)
    setMeta('name', 'twitter:title', document.title)
    setMeta('name', 'twitter:description', description)
    setMeta('name', 'twitter:image', image)
    setLink('canonical', url)

    const existing = document.getElementById('page-jsonld')
    if (existing) existing.remove()
    if (jsonLd) {
      const script = document.createElement('script')
      script.id = 'page-jsonld'
      script.type = 'application/ld+json'
      script.textContent = JSON.stringify(jsonLd)
      document.head.appendChild(script)
    }
  }, [title, description, path, jsonLd])

  return null
}

function setMeta(attr: 'name' | 'property', key: string, value: string) {
  let node = document.head.querySelector(`meta[${attr}="${key}"]`)
  if (!node) {
    node = document.createElement('meta')
    node.setAttribute(attr, key)
    document.head.appendChild(node)
  }
  node.setAttribute('content', value)
}

function setLink(rel: string, href: string) {
  let node = document.head.querySelector(`link[rel="${rel}"]`)
  if (!node) {
    node = document.createElement('link')
    node.setAttribute('rel', rel)
    document.head.appendChild(node)
  }
  node.setAttribute('href', href)
}
