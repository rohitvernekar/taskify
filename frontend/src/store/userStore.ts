/**
 * User identity store backed by sessionStorage.
 * Identity persists across in-tab page refreshes but is cleared on tab close.
 */
import { create } from 'zustand'
import { persist, createJSONStorage } from 'zustand/middleware'

export interface CurrentUser {
  id: number
  name: string
  role: 'product_manager' | 'engineer'
}

interface UserStoreState {
  currentUser: CurrentUser | null
  setCurrentUser: (user: CurrentUser) => void
  clearCurrentUser: () => void
}

export const useUserStore = create<UserStoreState>()(
  persist(
    (set) => ({
      currentUser: null,
      setCurrentUser: (user) => set({ currentUser: user }),
      clearCurrentUser: () => set({ currentUser: null }),
    }),
    {
      name: 'taskify_user',
      storage: createJSONStorage(() => sessionStorage),
    }
  )
)
