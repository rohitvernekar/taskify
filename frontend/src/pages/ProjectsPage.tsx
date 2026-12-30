/**
 * Projects page — the application's main landing screen.
 * Displays all projects (FR-002) and allows creating a new project (FR-003).
 * Route: /
 */
import { useState } from 'react'
import { useProjects } from '../hooks/useProjects'
import { ProjectList } from '../components/projects/ProjectList'
import { ProjectForm } from '../components/projects/ProjectForm'
import { LoadingSpinner } from '../components/ui/LoadingSpinner'

export function ProjectsPage() {
  const { projects, isLoading, error, refetch } = useProjects()
  const [showForm, setShowForm] = useState(false)

  return (
    <main className="max-w-6xl mx-auto px-4 py-8">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Projects</h1>
        <button
          onClick={() => setShowForm(true)}
          className="px-4 py-2 text-sm text-white bg-blue-600 rounded-lg hover:bg-blue-700"
        >
          + New Project
        </button>
      </div>

      {isLoading && <LoadingSpinner message="Loading projects…" />}
      {error && (
        <div className="text-red-500 text-center py-16">{error}</div>
      )}
      {!isLoading && !error && <ProjectList projects={projects} />}

      {showForm && (
        <ProjectForm
          onSuccess={() => {
            setShowForm(false)
            refetch()
          }}
          onCancel={() => setShowForm(false)}
        />
      )}
    </main>
  )
}
