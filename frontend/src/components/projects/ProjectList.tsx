/**
 * Renders all existing projects as a navigable list (FR-002).
 * Clicking a project navigates to its Kanban board.
 * Shows an EmptyState when no projects exist.
 */
import { useNavigate } from 'react-router-dom'
import { type ProjectResponse } from '../../hooks/useProjects'
import { EmptyState } from '../ui/EmptyState'

interface ProjectListProps {
  projects: ProjectResponse[]
}

export function ProjectList({ projects }: ProjectListProps) {
  const navigate = useNavigate()

  if (projects.length === 0) {
    return <EmptyState message="No projects yet. Create your first project to get started." />
  }

  return (
    <ul className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
      {projects.map((project) => (
        <li key={project.id}>
          <button
            onClick={() => navigate(`/projects/${project.id}`)}
            className="w-full text-left bg-white rounded-xl border border-gray-200 p-5 hover:border-blue-400 hover:shadow-md transition-all"
          >
            <h3 className="font-semibold text-gray-900 mb-1">{project.name}</h3>
            {project.description && (
              <p className="text-sm text-gray-500 line-clamp-2">{project.description}</p>
            )}
            <p className="text-xs text-gray-400 mt-2">
              Created by {project.creator.name}
            </p>
          </button>
        </li>
      ))}
    </ul>
  )
}
