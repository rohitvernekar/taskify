/**
 * Full-screen user identity picker shown when no identity is selected.
 * Fetches the 5 predefined users from the API and lets the user select one.
 */
import { useEffect, useState } from 'react'
import { useUserStore, type CurrentUser } from '../../store/userStore'

interface UserSelectorProps {
  onSelect?: (user: CurrentUser) => void
}

interface ApiUser {
  id: number
  name: string
  role: 'product_manager' | 'engineer'
}

export function UserSelector({ onSelect }: UserSelectorProps) {
  const setCurrentUser = useUserStore((s) => s.setCurrentUser)
  const [users, setUsers] = useState<ApiUser[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetch('/api/v1/users')
      .then((r) => {
        if (!r.ok) throw new Error('Failed to load users')
        return r.json() as Promise<ApiUser[]>
      })
      .then((data) => {
        setUsers(data)
        setLoading(false)
      })
      .catch(() => {
        setError('Could not load team members. Please refresh.')
        setLoading(false)
      })
  }, [])

  const handleSelect = (user: ApiUser) => {
    setCurrentUser(user)
    onSelect?.(user)
  }

  return (
    <div className="fixed inset-0 bg-gray-900 bg-opacity-80 flex items-center justify-center z-50">
      <div className="bg-white rounded-xl shadow-2xl p-8 w-full max-w-md">
        <h1 className="text-2xl font-bold text-gray-900 mb-2">Welcome to Taskify</h1>
        <p className="text-gray-500 mb-6">Select your identity to continue</p>

        {loading && <p className="text-gray-400 text-center">Loading team members…</p>}
        {error && <p className="text-red-600 text-center">{error}</p>}

        {!loading && !error && (
          <ul className="space-y-3">
            {users.map((user) => (
              <li key={user.id}>
                <button
                  onClick={() => handleSelect(user)}
                  className="w-full flex items-center gap-4 p-4 rounded-lg border border-gray-200 hover:border-blue-400 hover:bg-blue-50 transition-colors text-left"
                >
                  <div className="flex-1">
                    <p className="font-medium text-gray-900">{user.name}</p>
                    <p className="text-sm text-gray-500 capitalize">
                      {user.role.replace('_', ' ')}
                    </p>
                  </div>
                </button>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  )
}
