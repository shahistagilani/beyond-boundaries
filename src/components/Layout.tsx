import { useState } from 'react'
import { NavLink, Outlet } from 'react-router-dom'

const links = [
  { to: '/explore', label: 'Explore' },
  { to: '/saved', label: 'Saved' },
  { to: '/about', label: 'About' },
  { to: '/submit', label: 'Submit' },
]

export function Layout() {
  const [open, setOpen] = useState(false)

  return (
    <div className="flex min-h-svh flex-col">
      <a className="skip-link" href="#main">
        Skip to content
      </a>
      <header className="sticky top-0 z-30 border-b border-line/80 bg-paper/90 backdrop-blur">
        <div className="mx-auto flex max-w-6xl items-center justify-between gap-4 px-4 py-3 sm:px-6">
          <NavLink to="/" className="font-display text-xl font-semibold tracking-tight sm:text-2xl">
            Beyond Boundaries
          </NavLink>
          <nav className="hidden items-center gap-1 md:flex" aria-label="Primary">
            {links.map((link) => (
              <NavLink
                key={link.to}
                to={link.to}
                className={({ isActive }) =>
                  `rounded-full px-3 py-2 text-sm font-semibold ${
                    isActive ? 'bg-ink text-paper' : 'text-ink hover:bg-paper-2'
                  }`
                }
              >
                {link.label}
              </NavLink>
            ))}
          </nav>
          <button
            type="button"
            className="inline-flex min-h-11 min-w-11 items-center justify-center rounded-full border border-line md:hidden"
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
          <nav id="mobile-nav" className="border-t border-line px-4 py-3 md:hidden" aria-label="Primary">
            <div className="flex flex-col gap-1">
              {links.map((link) => (
                <NavLink
                  key={link.to}
                  to={link.to}
                  onClick={() => setOpen(false)}
                  className={({ isActive }) =>
                    `rounded-2xl px-3 py-3 text-base font-semibold ${
                      isActive ? 'bg-ink text-paper' : 'hover:bg-paper-2'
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
      <main id="main" className="flex-1">
        <Outlet />
      </main>
      <footer className="border-t border-line">
        <div className="mx-auto flex max-w-6xl flex-col gap-6 px-4 py-10 sm:flex-row sm:items-end sm:justify-between sm:px-6">
          <div>
            <p className="font-display text-2xl font-semibold">Beyond Boundaries</p>
            <p className="mt-2 max-w-md text-sm text-muted">
              A public guide to learning opportunities for students in India. Always confirm details on the official page before you apply.
            </p>
          </div>
          <div className="flex flex-wrap gap-4 text-sm font-semibold">
            <NavLink to="/explore">Explore</NavLink>
            <NavLink to="/about">About</NavLink>
            <NavLink to="/submit">Submit an opportunity</NavLink>
          </div>
        </div>
      </footer>
    </div>
  )
}
