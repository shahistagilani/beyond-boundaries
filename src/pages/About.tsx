import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { GlobeArt, StampArt } from '../components/Art'
import { PageMeta } from '../components/PageMeta'
import { fetchOpportunities } from '../lib/api'

export function About() {
  const [count, setCount] = useState<number | null>(null)

  useEffect(() => {
    fetchOpportunities(new URLSearchParams({ page_size: '1' }))
      .then((body) => setCount(body.total))
      .catch(() => setCount(null))
  }, [])

  return (
    <>
      <PageMeta
        title="About"
        description="Beyond Boundaries is a guide to official learning opportunities for students in India."
        path="/about"
      />
      <section className="border-b-[3px] border-ink bg-coral">
        <div className="mx-auto flex max-w-3xl items-center justify-between gap-4 px-4 py-10 sm:px-6">
          <div>
            <p className="stamp">About</p>
            <h1 className="mt-4 font-display text-4xl font-extrabold sm:text-5xl">A shorter path to the official page</h1>
          </div>
          <div className="hidden sm:block">
            <GlobeArt />
          </div>
        </div>
      </section>
      <div className="mx-auto max-w-3xl px-4 py-8 sm:px-6 sm:py-10">
        <div className="sticker space-y-5 p-6 text-lg leading-relaxed">
          <p>
            Beyond Boundaries is a friendly guide for high school and university students in India, roughly ages 14 to 25. It gathers scholarships, grants, exchanges, fellowships, conferences, Model UN, internships and externships in one list.
          </p>
          <p>
            Every listing points to the organiser’s own page. Beyond Boundaries does not run applications, charge students, or promise that a programme is open. If a deadline or amount was not confirmed from an official source, the listing says “Check official site”.
          </p>
          <p>
            {count === null
              ? 'The catalogue lists opportunities that are still open. Closed dates drop off the public list automatically.'
              : `The catalogue currently holds ${count} opportunities that are still open. Closed dates drop off the public list automatically.`}
          </p>
          <p>There are no student accounts, bookmarks, or saved lists. Nothing about a visitor is stored.</p>
          <div className="flex items-center gap-4">
            <StampArt />
            <Link to="/submit" className="btn-ink">
              Submit an opportunity
            </Link>
          </div>
        </div>
      </div>
    </>
  )
}
