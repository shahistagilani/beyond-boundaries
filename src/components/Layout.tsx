import { useEffect, useState } from 'react'
import { NavLink, Outlet, useLocation } from 'react-router-dom'
import { LogoMark } from './Art'
import { FactStrip } from './FactStrip'

const links = [
  { to: '/about', label: 'About' },
  { to: '/explore', label: 'Explore' },
  { to: '/guide', label: 'Talk to the guide' },
]

export function Layout() {
  const [open, setOpen] = useState(false)
  const location = useLocation()
  const showFacts = !location.pathname.startsWith('/admin')

  useEffect(() => {
    if (!open) return
    function onKey(event: KeyboardEvent) {
      if (event.key === 'Escape') setOpen(false)
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [open])

  return (
    <div className="flex min-h-svh flex-col">
      <a className="skip-link" href="#main">
        Skip to content
      </a>
      <header className="sticky top-0 z-30 border-b-[3px] border-ink bg-sun">
        <div className="mx-auto flex max-w-6xl items-center justify-between gap-3 px-4 py-3 sm:px-6">
          <NavLink to="/" className="flex min-w-0 items-center gap-2 font-display text-xl font-extrabold tracking-tight sm:text-2xl">
            <LogoMark className="h-11 w-auto shrink-0 sm:h-12" />
            <span className="truncate">Beyond Boundaries</span>
          </NavLink>
          <nav className="hidden items-center gap-2 md:flex" aria-label="Primary">
            {links.map((link) => (
              <NavLink
                key={link.to}
                to={link.to}
                className={({ isActive }) =>
                  `rounded-full border-[3px] border-ink px-3 py-1.5 text-sm font-extrabold ${
                    isActive ? 'bg-ink text-paper' : 'bg-card hover:bg-paper'
                  }`
                }
              >
                {link.label}
              </NavLink>
            ))}
          </nav>
          <button
            type="button"
            className="inline-flex min-h-11 min-w-11 items-center justify-center rounded-full border-[3px] border-ink bg-card md:hidden"
            aria-expanded={open}
            aria-controls="mobile-nav"
            onClick={() => setOpen((value) => !value)}
          >
            <span className="sr-only">{open ? 'Close menu' : 'Open menu'}</span>
            <span aria-hidden="true" className="text-lg leading-none">
              {open ? '×' : '☰'}
            </span>
          </button>
        </div>
        {open ? (
          <nav id="mobile-nav" className="border-t-[3px] border-ink bg-paper px-4 py-3 md:hidden" aria-label="Primary">
            <div className="flex flex-col gap-2">
              {links.map((link) => (
                <NavLink
                  key={link.to}
                  to={link.to}
                  onClick={() => setOpen(false)}
                  className={({ isActive }) =>
                    `rounded-2xl border-[3px] border-ink px-3 py-3 text-base font-extrabold ${
                      isActive ? 'bg-ink text-paper' : 'bg-card'
                    }`
                  }
                >
                  {link.label}
                </NavLink>
              ))}
            </div>
          </nav>
        ) : null}
      </header>
      {showFacts ? <FactStrip /> : null}
      <main id="main" className="flex-1">
        <Outlet />
      </main>
      <footer className="border-t-[3px] border-ink bg-ink text-paper">
        <div className="mx-auto flex max-w-6xl flex-col gap-6 px-4 py-10 sm:flex-row sm:items-end sm:justify-between sm:px-6">
          <div>
            <p className="flex items-center gap-2 font-display text-2xl font-extrabold">
              <LogoMark className="h-12 w-auto" />
              Beyond Boundaries
            </p>
            <p className="mt-2 text-sm font-extrabold tracking-[0.14em] text-accent uppercase">The world is your classroom</p>
            <p className="mt-2 max-w-md text-sm text-[#f3e7d4]">
              Free to use. No sign-up. Nothing about you is stored. Always check the official page before you apply.
            </p>
          </div>
          <div className="flex flex-wrap gap-4 text-sm font-extrabold">
            <NavLink to="/explore">Explore</NavLink>
            <NavLink to="/about">About</NavLink>
            <NavLink to="/submit">Submit an opportunity</NavLink>
            <NavLink to="/guide">Talk to the guide</NavLink>
            <NavLink to="/privacy">Privacy</NavLink>
          </div>
        </div>
      </footer>
    </div>
  )
}
