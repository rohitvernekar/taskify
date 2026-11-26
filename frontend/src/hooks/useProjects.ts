/**
 * Hook for fetching the list of all projects.
 * Uses the @hey-api/openapi-ts generated client for type-safe API calls.
 */
import { useEffect, useState, useCallback } from 'react'
import type { ProjectResponse } from '../client'
import { listProjectsApiV1ProjectsGet } from '../client'

// Re-export the generated type so existing component imports remain stable.
export type { ProjectResponse }

interface UseProjectsResult {
  projects: ProjectResponse[]
  isLoading: boolean
  error: string | null
  refetch: () => void
}

export function useProjects(): UseProjectsResult {
  const [projects, setProjects] = useState<ProjectResponse[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [tick, setTick] = useState(0)

  useEffect(() => {
    setIsLoading(true)
    setError(null)

    async function load() {
      const { data, error: apiError } = await listProjectsApiV1ProjectsGet()
      if (apiError || !data) {
        setError('Could not load projects. Please try again.')
      } else {
        setProjects(data)
      }
      setIsLoading(false)
    }

    load().catch(() => {
      setError('Could not load projects. Please try again.')
      setIsLoading(false)
    })
  }, [tick])

  const refetch = useCallback(() => setTick((t) => t + 1), [])

  return { projects, isLoading, error, refetch }
}
