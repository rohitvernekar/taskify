/**
 * Hook to access and update the current user identity.
 */
import { useUserStore, type CurrentUser } from '../store/userStore'

interface UseCurrentUserResult {
  currentUser: CurrentUser | null
  setCurrentUser: (user: CurrentUser) => void
  clearCurrentUser: () => void
}

export function useCurrentUser(): UseCurrentUserResult {
  const currentUser = useUserStore((s) => s.currentUser)
  const setCurrentUser = useUserStore((s) => s.setCurrentUser)
  const clearCurrentUser = useUserStore((s) => s.clearCurrentUser)

  return { currentUser, setCurrentUser, clearCurrentUser }
}
