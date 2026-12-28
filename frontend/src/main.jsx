import { lazy, Suspense } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import Home from './Home.jsx'
import './style.css'

const Admin = lazy(() => import('./Admin.jsx'))

createRoot(document.getElementById('root')).render(
  <BrowserRouter>
    <Suspense>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/admin" element={<Admin />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Suspense>
  </BrowserRouter>,
)
