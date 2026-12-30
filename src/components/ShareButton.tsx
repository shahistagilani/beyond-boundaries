import { useEffect, useState } from 'react'

type Props = {
  title: string
  text?: string
  path: string
  fullWidth?: boolean
  tone?: 'sun' | 'ghost'
}

export function ShareButton({ title, text, path, fullWidth = false, tone = 'sun' }: Props) {
  const [copied, setCopied] = useState(false)
  const [copyError, setCopyError] = useState('')
  const [open, setOpen] = useState(false)
  const url = typeof window === 'undefined' ? path : new URL(path, window.location.origin).toString()
  const shareText = text ?? title

  async function nativeShare() {
    if (navigator.share) {
      try {
        await navigator.share({ title, text: shareText, url })
        return
      } catch (error) {
        if (error instanceof DOMException && error.name === 'AbortError') return
      }
    }
    setOpen((value) => !value)
  }

  async function copyLink() {
    try {
      await navigator.clipboard.writeText(url)
      setCopied(true)
    } catch {
      setCopied(false)
      setCopyError('The link could not be copied. Try again.')
    }
  }

  useEffect(() => {
    if (!open) return
    function onKey(event: KeyboardEvent) {
      if (event.key === 'Escape') setOpen(false)
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [open])

  const whatsapp = `https://wa.me/?text=${encodeURIComponent(`${title}\nCheck the deadline and apply on the official site:\n${url}`)}`

  return (
    <div className={`relative ${fullWidth ? 'w-full sm:w-auto' : ''} ${open ? 'z-30' : ''}`}>
      <button
        type="button"
        className={`${tone === 'ghost' ? 'btn-ghost' : 'btn-sun'} text-sm ${fullWidth ? 'w-full sm:w-auto' : ''}`}
        onClick={nativeShare}
        aria-expanded={open}
        aria-haspopup="menu"
      >
        Share this opportunity
      </button>
      {open ? (
        <div role="menu" className="absolute right-0 z-30 mt-2 grid min-w-44 gap-2 rounded-2xl border-[3px] border-ink bg-card p-3 shadow-[4px_4px_0_#163583]">
          <a className="btn-ghost text-sm" href={whatsapp} target="_blank" rel="noopener noreferrer">
            WhatsApp
          </a>
          <button type="button" className="btn-ghost text-sm" onClick={copyLink}>
            {copied ? 'Link copied' : 'Copy link'}
          </button>
          {copyError ? <p className="text-sm font-semibold text-accent-dark">{copyError}</p> : null}
        </div>
      ) : null}
    </div>
  )
}
