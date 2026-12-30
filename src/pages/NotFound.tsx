import { Link } from 'react-router-dom'
import { PageMeta } from '../components/PageMeta'

export function NotFound() {
  return (
    <div className="mx-auto max-w-3xl px-4 py-16 sm:px-6">
      <PageMeta
        title="Page not found"
        description="This Beyond Boundaries page does not exist. You can go back to Explore."
        path={window.location.pathname}
      />
      <h1 className="font-display text-4xl font-extrabold">Page not found</h1>
      <p className="mt-4 font-semibold text-muted">This address is not a page on this site. You can browse open opportunities instead.</p>
      <Link to="/explore" className="btn-ghost mt-6 text-sm">
        Browse opportunities
      </Link>
    </div>
  )
}
