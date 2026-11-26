/**
 * Persistent header component showing the current user identity.
 * Always visible per FR-014. Includes a "Switch User" button.
 */
import { useState } from 'react'
import { useCurrentUser } from '../../hooks/useCurrentUser'
import { UserSelector } from './UserSelector'

export function IdentityBadge() {
  const { currentUser } = useCurrentUser()
  const [showSelector, setShowSelector] = useState(false)

  if (currentUser === null) return null

  return (
    <>
      <div className="flex items-center gap-3">
        <div className="text-right">
          <p className="text-sm font-medium text-gray-900">{currentUser.name}</p>
          <p className="text-xs text-gray-500 capitalize">
            {currentUser.role.replace('_', ' ')}
          </p>
        </div>
        <button
          onClick={() => setShowSelector(true)}
          className="text-xs text-blue-600 hover:text-blue-800 underline whitespace-nowrap"
        >
          Switch User
        </button>
      </div>

      {showSelector && (
        <UserSelector onSelect={() => setShowSelector(false)} />
      )}
    </>
  )
}
