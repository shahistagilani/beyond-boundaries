import { Navigate, Route, Routes } from 'react-router-dom'
import { Layout } from './components/Layout'
import { About } from './pages/About'
import { Admin } from './pages/Admin'
import { AdminAgent } from './pages/AdminAgent'
import { AdminOpportunity } from './pages/AdminOpportunity'
import { Detail } from './pages/Detail'
import { Explore } from './pages/Explore'
import { Home } from './pages/Home'
import { NotFound } from './pages/NotFound'
import { Submit } from './pages/Submit'

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path="/" element={<Home />} />
        <Route path="/explore" element={<Explore />} />
        <Route path="/opportunities/:id" element={<Detail />} />
        <Route path="/about" element={<About />} />
        <Route path="/submit" element={<Submit />} />
        <Route path="/admin" element={<Admin />} />
        <Route path="/admin/agent" element={<AdminAgent />} />
        <Route path="/admin/new" element={<AdminOpportunity />} />
        <Route path="/admin/opportunities/:id" element={<AdminOpportunity />} />
        <Route path="/saved" element={<Navigate to="/explore" replace />} />
        <Route path="*" element={<NotFound />} />
      </Route>
    </Routes>
  )
}
