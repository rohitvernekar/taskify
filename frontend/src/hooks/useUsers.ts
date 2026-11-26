/**
 * Hook for fetching the list of all predefined team members.
 * Used by forms that require an assignee dropdown (FR-012).
 * Uses the @hey-api/openapi-ts generated client for type-safe API calls.
 */
import { useEffect, useState } from 'react'
import type { UserResponse } from '../client'
import { listUsersApiV1UsersGet } from '../client'

export type { UserResponse }

interface UseUsersResult {
  users: UserResponse[]
  isLoading: boolean
}

export function useUsers(): UseUsersResult {
  const [users, setUsers] = useState<UserResponse[]>([])
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    async function load() {
      const { data } = await listUsersApiV1UsersGet()
      if (data) setUsers(data)
      setIsLoading(false)
    }
    load().catch(() => setIsLoading(false))
  }, [])

  return { users, isLoading }
}
