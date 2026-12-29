import { Route, Routes } from 'react-router-dom'
import { Layout } from './components/Layout'
import { About } from './pages/About'
import { Detail } from './pages/Detail'
import { Explore } from './pages/Explore'
import { Home } from './pages/Home'
import { Saved } from './pages/Saved'
import { Submit } from './pages/Submit'

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path="/" element={<Home />} />
        <Route path="/explore" element={<Explore />} />
        <Route path="/opportunities/:id" element={<Detail />} />
        <Route path="/saved" element={<Saved />} />
        <Route path="/about" element={<About />} />
        <Route path="/submit" element={<Submit />} />
      </Route>
    </Routes>
  )
}
