/**
 * Hook for fetching tasks for a specific project.
 * Uses the @hey-api/openapi-ts generated client for type-safe API calls.
 */
import { useEffect, useState, useCallback } from 'react'
import type { TaskResponse, UserResponse } from '../client'
import { listTasksApiV1ProjectsProjectIdTasksGet } from '../client'

// Re-export generated types so existing component imports remain stable.
export type { TaskResponse }

/** Alias kept for backward compatibility with components that import UserSummary. */
export type UserSummary = UserResponse

interface UseTasksResult {
  tasks: TaskResponse[]
  isLoading: boolean
  error: string | null
  refetch: () => void
}

export function useTasks(projectId: number): UseTasksResult {
  const [tasks, setTasks] = useState<TaskResponse[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [tick, setTick] = useState(0)

  useEffect(() => {
    setIsLoading(true)
    setError(null)

    async function load() {
      const { data, error: apiError } = await listTasksApiV1ProjectsProjectIdTasksGet({
        path: { project_id: projectId },
      })
      if (apiError || !data) {
        setError('Could not load tasks. Please try again.')
      } else {
        setTasks(data)
      }
      setIsLoading(false)
    }

    load().catch(() => {
      setError('Could not load tasks. Please try again.')
      setIsLoading(false)
    })
  }, [projectId, tick])

  const refetch = useCallback(() => setTick((t) => t + 1), [])

  return { tasks, isLoading, error, refetch }
}
