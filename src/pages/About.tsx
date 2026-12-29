import { Link } from 'react-router-dom'
import { LAST_CATALOGUE_CHECK, opportunities } from '../data/opportunities'
import { formatVerified } from '../lib/format'

export function About() {
  return (
    <div className="mx-auto max-w-3xl px-4 py-10 sm:px-6 sm:py-14">
      <p className="text-sm font-semibold tracking-[0.16em] text-accent-dark uppercase">About</p>
      <h1 className="mt-3 font-display text-4xl font-semibold sm:text-5xl">A shorter path to the official page</h1>
      <div className="mt-8 space-y-5 text-lg leading-relaxed text-muted">
        <p>
          Beyond Boundaries is a public guide for high school and university students in India, roughly ages 14 to 25. It gathers scholarships, grants, exchanges, fellowships, conferences, Model UN, internships and externships in one list.
        </p>
        <p>
          Every listing points to the organiser’s own page. Beyond Boundaries does not run applications, charge students, or promise that a programme is open. If a deadline or amount was not confirmed from an official source, the listing says “Check official site”.
        </p>
        <p>
          The catalogue currently holds {opportunities.length} opportunities. Each one has a last-verified date. This set was checked on {formatVerified(LAST_CATALOGUE_CHECK)}.
        </p>
        <p>
          Saved items stay on your device. There is no sign-in in this version.
        </p>
      </div>
      <Link
        to="/submit"
        className="mt-8 inline-flex min-h-12 items-center rounded-full bg-ink px-5 font-semibold text-paper"
      >
        Submit an opportunity
      </Link>
    </div>
  )
}
