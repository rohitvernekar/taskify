/**
 * Full task detail modal.
 * Displays all task fields, inline edit for title/description,
 * reassignment dropdown, and embedded CommentList.
 */
import { useState } from 'react'
import { useCurrentUser } from '../../hooks/useCurrentUser'
import { useUsers } from '../../hooks/useUsers'
import { CommentList } from './CommentList'
import type { UserResponse } from '../../hooks/useUsers'

interface TaskDetailData {
  id: number
  title: string
  description: string | null
  column: string
  assignee: UserResponse
  creator: UserResponse
  created_at: string
}

interface TaskDetailProps {
  task: TaskDetailData
  onClose: () => void
  onUpdate?: (taskId: number, data: { title?: string; description?: string | null; assignee_id?: number }) => Promise<void>
}

export function TaskDetail({ task, onClose, onUpdate }: TaskDetailProps) {
  const { currentUser } = useCurrentUser()
  const { users } = useUsers()
  const [editingTitle, setEditingTitle] = useState(false)
  const [titleValue, setTitleValue] = useState(task.title)
  const [titleError, setTitleError] = useState<string | null>(null)
  const [editingDesc, setEditingDesc] = useState(false)
  const [descValue, setDescValue] = useState(task.description ?? '')

  const handleSaveTitle = async () => {
    setTitleError(null)
    if (!titleValue.trim()) {
      setTitleError('Title cannot be empty')
      return
    }
    if (titleValue.trim().length > 100) {
      setTitleError('Title must be 100 characters or fewer')
      return
    }
    if (onUpdate) await onUpdate(task.id, { title: titleValue.trim() })
    setEditingTitle(false)
  }

  const handleSaveDesc = async () => {
    if (onUpdate) await onUpdate(task.id, { description: descValue.trim() || null })
    setEditingDesc(false)
  }

  const handleReassign = async (newAssigneeId: number) => {
    if (onUpdate) await onUpdate(task.id, { assignee_id: newAssigneeId })
  }

  const columnLabel: Record<string, string> = {
    todo: 'To Do',
    in_progress: 'In Progress',
    in_review: 'In Review',
    done: 'Done',
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-40 flex items-center justify-center z-40 p-4">
      <div className="bg-white rounded-xl shadow-xl w-full max-w-2xl max-h-[90vh] overflow-y-auto">
        <div className="p-6">
          <div className="flex justify-between items-start mb-4">
            {editingTitle ? (
              <div className="flex-1 mr-4">
                <input
                  className="w-full border rounded px-2 py-1 text-lg font-bold"
                  value={titleValue}
                  maxLength={100}
                  onChange={(e) => setTitleValue(e.target.value)}
                  autoFocus
                />
                {titleError && <p className="text-red-500 text-xs mt-1">{titleError}</p>}
                <div className="flex gap-2 mt-1">
                  <button onClick={handleSaveTitle} className="text-xs bg-blue-600 text-white px-2 py-1 rounded">Save</button>
                  <button onClick={() => { setEditingTitle(false); setTitleValue(task.title) }} className="text-xs text-gray-500">Cancel</button>
                </div>
              </div>
            ) : (
              <h2
                className="text-xl font-bold text-gray-900 flex-1 mr-4 cursor-pointer hover:text-blue-600"
                onClick={() => setEditingTitle(true)}
                title="Click to edit"
              >
                {task.title}
              </h2>
            )}
            <button onClick={onClose} className="text-gray-400 hover:text-gray-600 text-xl">✕</button>
          </div>

          <div className="grid grid-cols-2 gap-4 text-sm text-gray-600 mb-4">
            <div>
              <span className="font-medium">Status:</span> {columnLabel[task.column] ?? task.column}
            </div>
            <div>
              <span className="font-medium">Created by:</span> {task.creator.name}
            </div>
            <div>
              <span className="font-medium">Assignee:</span>
              {currentUser !== null ? (
                <select
                  className="ml-2 border rounded px-1 py-0.5 text-sm"
                  defaultValue={task.assignee.id}
                  onChange={(e) => handleReassign(Number(e.target.value))}
                >
                  {users.map((u) => (
                    <option key={u.id} value={u.id}>{u.name}</option>
                  ))}
                </select>
              ) : (
                <span className="ml-1">{task.assignee.name}</span>
              )}
            </div>
            <div>
              <span className="font-medium">Created:</span>{' '}
              {new Date(task.created_at).toLocaleDateString()}
            </div>
          </div>

          <div className="mb-4">
            <div className="flex items-center justify-between mb-1">
              <span className="text-sm font-medium text-gray-700">Description</span>
              {!editingDesc && (
                <button onClick={() => setEditingDesc(true)} className="text-xs text-blue-600 hover:underline">Edit</button>
              )}
            </div>
            {editingDesc ? (
              <div>
                <textarea
                  className="w-full border rounded p-2 text-sm resize-none"
                  rows={4}
                  maxLength={2000}
                  value={descValue}
                  onChange={(e) => setDescValue(e.target.value)}
                />
                <div className="flex gap-2 mt-1">
                  <button onClick={handleSaveDesc} className="text-xs bg-blue-600 text-white px-2 py-1 rounded">Save</button>
                  <button onClick={() => { setEditingDesc(false); setDescValue(task.description ?? '') }} className="text-xs text-gray-500">Cancel</button>
                </div>
              </div>
            ) : (
              <p className="text-sm text-gray-600">
                {task.description ?? <span className="italic text-gray-400">No description</span>}
              </p>
            )}
          </div>

          <CommentList taskId={task.id} />
        </div>
      </div>
    </div>
  )
}
