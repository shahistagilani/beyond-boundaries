import { Link } from 'react-router-dom'
import { GlobeArt } from '../components/Art'
import { PageMeta } from '../components/PageMeta'

export function About() {
  return (
    <>
      <PageMeta
        title="About"
        description="Beyond Boundaries helps students in India find scholarships, exchanges, internships, and global programmes in one honest place. Free to use, with no sign-up and nothing stored."
        path="/about"
      />
      <section className="border-b-[3px] border-ink bg-coral">
        <div className="mx-auto flex max-w-3xl items-center justify-between gap-4 px-4 py-10 sm:px-6">
          <div>
            <p className="stamp">About</p>
            <h1 className="mt-4 font-display text-4xl font-extrabold sm:text-5xl">Opportunity, not ability, is the gap</h1>
          </div>
          <div className="hidden sm:block">
            <GlobeArt />
          </div>
        </div>
      </section>
      <div className="mx-auto max-w-3xl px-4 py-8 sm:px-6 sm:py-10">
        <div className="sticker space-y-5 p-6 text-lg leading-relaxed">
          <p>
            India’s young people have enormous talent and potential. Many students, especially outside the big cities or the first in their family to apply, never hear about the scholarships, exchanges, internships, conferences, and global programmes that already exist. Others find them too late. The chances are scattered across sites and buried in jargon.
          </p>
          <p>
            The gap is opportunity, not ability. A student can be ready and still miss a deadline, or never see the official page at all.
          </p>
          <p>
            Beyond Boundaries exists to close that gap. We bring these chances into one clear, honest place, so every student can find what fits, apply with confidence, and shine on a global stage. This is for you too, including if you are applying for the first time. Parents can use the same pages to check cost, dates, and the official source.
          </p>
          <p>
            Every opportunity links to the organiser’s own page. We check listings and date-stamp them when a detail has been verified. If a deadline or amount was not confirmed from an official source, the opportunity says “Check official site”.
          </p>
          <p>
            The site is free to use. There is no sign-up, and nothing about a visitor is stored. Beyond Boundaries does not run applications or guarantee selection. Closed dates drop off the public list automatically.
          </p>
          <div className="flex flex-col gap-3 sm:flex-row">
            <Link to="/explore" className="btn-ink">
              Explore opportunities
            </Link>
            <Link to="/guide" className="btn-ghost">
              Talk to the guide
            </Link>
          </div>
        </div>
      </div>
    </>
  )
}
