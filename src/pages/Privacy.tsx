import { Link } from 'react-router-dom'
import { PageMeta } from '../components/PageMeta'

export function Privacy() {
  return (
    <>
      <PageMeta
        title="Privacy"
        description="How Beyond Boundaries handles information. Students and parents do not need an account. Admin sign-in uses Google through Neon Auth."
        path="/privacy"
      />
      <section className="border-b-[3px] border-ink bg-mint">
        <div className="mx-auto max-w-3xl px-4 py-10 sm:px-6">
          <p className="stamp">Privacy</p>
          <h1 className="mt-4 font-display text-4xl font-extrabold sm:text-5xl">Privacy policy</h1>
          <p className="mt-4 text-lg font-semibold">Last updated: 31 December 2026</p>
        </div>
      </section>
      <div className="mx-auto max-w-3xl px-4 py-8 sm:px-6 sm:py-10">
        <article className="sticker space-y-8 p-6 text-lg leading-relaxed">
          <section>
            <h2 className="font-display text-2xl font-extrabold">Who we are</h2>
            <p className="mt-3">
              Beyond Boundaries is a free directory of learning opportunities for students in India. It is run by Shahista Gilani. If you have a privacy question, email{' '}
              <a className="font-extrabold underline" href="mailto:shahistagilani@gmail.com">
                shahistagilani@gmail.com
              </a>
              .
            </p>
          </section>

          <section>
            <h2 className="font-display text-2xl font-extrabold">Students and parents</h2>
            <p className="mt-3">
              You do not need an account or a sign-up to browse, search, or open an opportunity. We do not keep a profile about you. A search is used to find matching opportunities. It is not saved to a profile, and it is not tied to your name.
            </p>
            <p className="mt-3">
              The submit form does not send your note to us, and nothing typed there is stored. The guide page is not open yet, and nothing typed there is saved.
            </p>
            <p className="mt-3">
              Your browser tab may keep a few practical notes for that visit only: the list of categories, the scroll position on Explore, and which listing you opened from Explore. These stay in the tab’s session storage. They are not a profile, and they are not used to identify you.
            </p>
            <p className="mt-3">
              To slow down abuse, a few busy routes keep a short counter: public search, the admin drafting tool, and the catalogue connection used by other tools. The server reads the request’s IP address, groups IPv4 addresses by /24 and IPv6 addresses by /64, and stores only a SHA-256 hash of that network, with a request count and the start of the current minute. The raw IP address is not stored. The counter uses the current minute and the minute before it. When a later limited request arrives, rows older than that are deleted, up to 25 at a time. There is no separate daily cleanup, so if no limited request arrives, an old row can stay until the next one. This counter is not a search history.
            </p>
          </section>

          <section>
            <h2 className="font-display text-2xl font-extrabold">Admin sign-in</h2>
            <p className="mt-3">
              Google sign-in is only for site administrators. It is not offered to students or parents. Administrators can also sign in with an email address and password. Both paths go through Neon Auth.
            </p>
            <p className="mt-3">
              When an administrator continues with Google, the sign-in asks Google for the basic profile and email address. Neon Auth receives the administrator’s name, email address, and profile picture, and stores those account details with the admin role. Beyond Boundaries uses the email address and role only to sign in and to check that the account is an admin. The site does not sell this information, and it does not share it with advertisers.
            </p>
            <p className="mt-3">
              Beyond Boundaries’ use of information received from Google APIs follows the{' '}
              <a
                className="font-extrabold underline"
                href="https://developers.google.com/terms/api-services-user-data-policy"
                target="_blank"
                rel="noopener noreferrer"
              >
                Google API Services User Data Policy
              </a>
              , including the Limited Use requirements.
            </p>
          </section>

          <section>
            <h2 className="font-display text-2xl font-extrabold">Services that help run the site</h2>
            <ul className="mt-3 list-disc space-y-2 pl-6">
              <li>Vercel hosts the website and the API.</li>
              <li>Neon stores the opportunity catalogue, the short abuse counters, admin drafting history, and admin accounts through Neon Auth.</li>
              <li>Vercel Blob stores opportunity images and poster photos uploaded by an administrator.</li>
              <li>
                Vercel AI Gateway is used when an administrator asks the drafting tool to read a link, a poster, or notes. The default drafting model is Google Gemini 2.5 Flash. The same gateway can also receive a visitor’s search words when meaning-based search is configured, so the catalogue can be ranked. Those search words are not saved to a profile.
              </li>
              <li>LangSmith tracing is used only by the admin drafting tool, and only when that tracing is switched on.</li>
              <li>Google Fonts delivers the fonts used on the pages. That request goes to Google so the fonts can load.</li>
            </ul>
          </section>

          <section>
            <h2 className="font-display text-2xl font-extrabold">Links and sharing</h2>
            <p className="mt-3">
              Opportunity pages link to official external sites. Those sites have their own privacy policies. We do not control what they collect after you leave.
            </p>
            <p className="mt-3">
              Share uses your device’s share sheet when the browser offers one. If it does not, you can copy the link, or open WhatsApp with the opportunity title and link already filled in. We do not receive a copy of who you shared it with.
            </p>
          </section>

          <section>
            <h2 className="font-display text-2xl font-extrabold">Cookies</h2>
            <p className="mt-3">
              Public pages do not set advertising cookies or tracking cookies. When an administrator signs in, Neon Auth sets a session cookie so the admin pages know that person is signed in. Signing out ends that session. We do not use that cookie for students or parents who only browse the site.
            </p>
          </section>

          <section>
            <h2 className="font-display text-2xl font-extrabold">India’s data protection law and children</h2>
            <p className="mt-3">
              This policy is written with India’s Digital Personal Data Protection Act, 2023 in mind. Students and parents can use the public site without giving us personal data. We do not ask a visitor for a name, age, school, phone number, or other personal details, and we do not collect children’s data through the public pages.
            </p>
            <p className="mt-3">
              If you are an administrator and want your admin account deleted, email{' '}
              <a className="font-extrabold underline" href="mailto:shahistagilani@gmail.com">
                shahistagilani@gmail.com
              </a>
              . A visitor who has only browsed the public site does not have a profile for us to delete. If you think we hold something about you, write to the same address and say what you want removed.
            </p>
          </section>

          <section>
            <h2 className="font-display text-2xl font-extrabold">Changes to this policy</h2>
            <p className="mt-3">
              If this policy changes, we will update this page and the date at the top. The current version is the one on this page.
            </p>
            <p className="mt-4">
              <Link to="/about" className="font-extrabold underline">
                Read about Beyond Boundaries
              </Link>
            </p>
          </section>
        </article>
      </div>
    </>
  )
}
