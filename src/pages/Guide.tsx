import { GuidePanel } from '../components/GuidePanel'
import { PageMeta } from '../components/PageMeta'

export function Guide() {
  return (
    <>
      <PageMeta
        title="Talk to the guide"
        description="Talk to the guide about scholarships, exchanges, and internships for students in India. The guide is coming soon, and nothing you type is saved."
        path="/guide"
      />
      <section className="border-b-[3px] border-ink bg-lilac">
        <div className="mx-auto max-w-6xl px-4 py-10 sm:px-6 sm:py-12">
          <p className="stamp">Guide</p>
          <h1 className="mt-4 font-display text-4xl font-extrabold sm:text-5xl">Talk to the guide</h1>
          <p className="mt-4 max-w-2xl font-semibold">
            Tell us your class, the kind of opportunity, or a country. The guide is coming soon. You do not need an account, and nothing you type is saved.
          </p>
        </div>
      </section>
      <div className="mx-auto max-w-6xl px-4 py-8 sm:px-6 sm:py-10">
        <GuidePanel showTitle={false} />
      </div>
    </>
  )
}
