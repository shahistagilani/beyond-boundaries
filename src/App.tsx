import { lazy, Suspense } from 'react'
import { Navigate, Route, Routes } from 'react-router-dom'
import { Layout } from './components/Layout'
import { About } from './pages/About'
import { Detail } from './pages/Detail'
import { Explore } from './pages/Explore'
import { Guide } from './pages/Guide'
import { Home } from './pages/Home'
import { NotFound } from './pages/NotFound'
import { Privacy } from './pages/Privacy'
import { Submit } from './pages/Submit'

const Admin = lazy(() => import('./pages/Admin').then((module) => ({ default: module.Admin })))
const AdminAgent = lazy(() => import('./pages/AdminAgent').then((module) => ({ default: module.AdminAgent })))
const AdminOpportunity = lazy(() =>
  import('./pages/AdminOpportunity').then((module) => ({ default: module.AdminOpportunity })),
)

export default function App() {
  return (
    <Suspense fallback={<p className="mx-auto max-w-3xl px-4 py-16 font-semibold">Loading the page…</p>}>
      <Routes>
        <Route element={<Layout />}>
          <Route path="/" element={<Home />} />
          <Route path="/explore" element={<Explore />} />
          <Route path="/guide" element={<Guide />} />
          <Route path="/opportunities/:id" element={<Detail />} />
          <Route path="/about" element={<About />} />
          <Route path="/privacy" element={<Privacy />} />
          <Route path="/submit" element={<Submit />} />
          <Route path="/admin" element={<Admin />} />
          <Route path="/admin/agent" element={<AdminAgent />} />
          <Route path="/admin/new" element={<AdminOpportunity />} />
          <Route path="/admin/opportunities/:id" element={<AdminOpportunity />} />
          <Route path="/saved" element={<Navigate to="/explore" replace />} />
          <Route path="*" element={<NotFound />} />
        </Route>
      </Routes>
    </Suspense>
  )
}
