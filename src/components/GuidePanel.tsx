import { useState, type FormEvent } from 'react'

const GUIDE_PROMPTS = ['Fully funded exchanges for Class 11', 'Online internships', 'Scholarships closing soon']

export function GuidePanel({ showTitle = true }: { showTitle?: boolean }) {
  const [guideNote, setGuideNote] = useState('')

  function onGuideSubmit(event: FormEvent) {
    event.preventDefault()
    setGuideNote('The guide is coming soon.')
  }

  return (
    <section className="sticker bg-card p-5 sm:p-6" aria-labelledby={showTitle ? 'guide-heading' : undefined} aria-label={showTitle ? undefined : 'Talk to the guide'}>
      {showTitle ? (
        <>
          <p className="stamp">Guide</p>
          <h2 id="guide-heading" className="mt-3 font-display text-3xl font-extrabold">
            Talk to the guide
          </h2>
        </>
      ) : null}
      <p className={`${showTitle ? 'mt-4' : ''} max-w-xl rounded-[1.2rem] border-[3px] border-ink bg-mint px-4 py-3 font-semibold`}>
        You can ask about your class, the kind of opportunity, or a country. The guide is coming soon. Nothing you type is saved.
      </p>
      <ul className="mt-4 flex flex-wrap gap-2" aria-label="Example questions">
        {GUIDE_PROMPTS.map((prompt) => (
          <li key={prompt}>
            <button
              type="button"
              className="min-h-11 rounded-full border-[3px] border-ink bg-sun px-4 py-2 text-sm font-extrabold"
              onClick={() => setGuideNote('The guide is coming soon.')}
            >
              {prompt}
            </button>
          </li>
        ))}
      </ul>
      <form className="mt-4 flex flex-col gap-3 sm:flex-row" onSubmit={onGuideSubmit}>
        <label className="sr-only" htmlFor="guide-input">
          Ask the guide
        </label>
        <input
          id="guide-input"
          className="field min-h-12 flex-1 rounded-full px-5"
          placeholder="For example: fully funded exchange for Class 11"
          disabled
        />
        <button type="submit" className="btn-ink min-h-12 px-5" disabled>
          Send
        </button>
      </form>
      <p className="mt-3 font-semibold" role="status">
        {guideNote || 'The guide is coming soon.'}
      </p>
    </section>
  )
}
