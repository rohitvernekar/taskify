/**
 * Root application component.
 * Wraps the router, enforces the user-identity gate (FR-001), and renders
 * the persistent IdentityBadge (FR-014) on every page.
 */
import { useState } from 'react'
import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { useCurrentUser } from './hooks/useCurrentUser'
import { UserSelector } from './components/ui/UserSelector'
import { IdentityBadge } from './components/ui/IdentityBadge'
import { ProjectsPage } from './pages/ProjectsPage'
import { BoardPage } from './pages/BoardPage'

/** Inner layout rendered once an identity is selected. */
function AppLayout() {
  const { currentUser, setCurrentUser } = useCurrentUser()

  if (currentUser === null) {
    return <UserSelector onSelect={setCurrentUser} />
  }

  return (
    <div className="min-h-screen bg-gray-100">
      <header className="bg-white border-b border-gray-200 px-4 py-3 flex items-center justify-between">
        <span className="font-bold text-lg text-blue-700">Taskify</span>
        <IdentityBadge />
      </header>

      <Routes>
        <Route path="/" element={<ProjectsPage />} />
        <Route path="/projects/:projectId" element={<BoardPage />} />
      </Routes>
    </div>
  )
}

export function App() {
  return (
    <BrowserRouter>
      <AppLayout />
    </BrowserRouter>
  )
}
