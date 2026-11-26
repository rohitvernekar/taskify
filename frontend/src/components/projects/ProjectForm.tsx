/**
 * Modal form for creating a new project.
 * Requires a selected user (X-User-Id header).
 * FR-003: name required, max 100 chars; description optional, max 2000 chars.
 * SC-007: validation errors shown inline within 1 second of failed submission.
 */
import { useState } from 'react'
import { useUserStore } from '../../store/userStore'
import type { ProjectResponse } from '../../hooks/useProjects'

interface ProjectFormProps {
  onSuccess: (project: ProjectResponse) => void
  onCancel: () => void
}

export function ProjectForm({ onSuccess, onCancel }: ProjectFormProps) {
  const currentUser = useUserStore((s) => s.currentUser)
  const [name, setName] = useState('')
  const [description, setDescription] = useState('')
  const [nameError, setNameError] = useState<string | null>(null)
  const [submitError, setSubmitError] = useState<string | null>(null)
  const [submitting, setSubmitting] = useState(false)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setNameError(null)
    setSubmitError(null)

    // Client-side validation (SC-007 — inline within 1 s)
    if (!name.trim()) {
      setNameError('Project name is required')
      return
    }
    if (name.trim().length > 100) {
      setNameError('Project name must be 100 characters or fewer')
      return
    }

    if (currentUser === null) return

    setSubmitting(true)
    try {
      const r = await fetch('/api/v1/projects', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-User-Id': String(currentUser.id),
        },
        body: JSON.stringify({
          name: name.trim(),
          description: description.trim() || null,
        }),
      })
      if (!r.ok) {
        const err = await r.json().catch(() => null) as { detail?: string } | null
        throw new Error(err?.detail ?? 'Failed to create project')
      }
      const project = await r.json() as ProjectResponse
      onSuccess(project)
    } catch (err) {
      setSubmitError(err instanceof Error ? err.message : 'Failed to create project. Please try again.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-40 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-xl shadow-xl w-full max-w-md">
        <div className="p-6">
          <div className="flex items-center justify-between mb-5">
            <h2 className="text-lg font-bold text-gray-900">New Project</h2>
            <button
              onClick={onCancel}
              className="text-gray-400 hover:text-gray-600 text-xl"
              aria-label="Close"
            >
              ✕
            </button>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label htmlFor="project-name" className="block text-sm font-medium text-gray-700">
                Name <span className="text-red-500">*</span>
              </label>
              <input
                id="project-name"
                type="text"
                maxLength={100}
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="e.g. Mobile App Redesign"
                className="mt-1 w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                autoFocus
              />
              {nameError && (
                <p className="text-red-500 text-xs mt-1" role="alert">{nameError}</p>
              )}
            </div>

            <div>
              <label htmlFor="project-description" className="block text-sm font-medium text-gray-700">
                Description
              </label>
              <textarea
                id="project-description"
                maxLength={2000}
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder="Optional — describe the project goals"
                rows={3}
                className="mt-1 w-full border border-gray-300 rounded-lg px-3 py-2 text-sm resize-none focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>

            {submitError && (
              <p className="text-red-500 text-sm" role="alert">{submitError}</p>
            )}

            <div className="flex justify-end gap-3 pt-2">
              <button
                type="button"
                onClick={onCancel}
                className="px-4 py-2 text-sm text-gray-600 border border-gray-300 rounded-lg hover:bg-gray-50"
              >
                Cancel
              </button>
              <button
                type="submit"
                disabled={submitting}
                className="px-4 py-2 text-sm text-white bg-blue-600 rounded-lg hover:bg-blue-700 disabled:opacity-50"
              >
                {submitting ? 'Creating…' : 'Create Project'}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  )
}
