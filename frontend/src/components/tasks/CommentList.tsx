/**
 * Comment thread for a task.
 * Supports add, edit (inline), and delete with confirmation.
 */
import { useState } from 'react'
import { useComments } from '../../hooks/useComments'
import { EmptyState } from '../ui/EmptyState'
import { ConfirmDialog } from '../ui/ConfirmDialog'

interface CommentListProps {
  taskId: number
}

export function CommentList({ taskId }: CommentListProps) {
  const { comments, isLoading, addComment, editComment, deleteComment } = useComments(taskId)
  const [newBody, setNewBody] = useState('')
  const [newError, setNewError] = useState<string | null>(null)
  const [editingId, setEditingId] = useState<number | null>(null)
  const [editBody, setEditBody] = useState('')
  const [editError, setEditError] = useState<string | null>(null)
  const [deletingId, setDeletingId] = useState<number | null>(null)

  const handleAdd = async () => {
    setNewError(null)
    if (!newBody.trim()) {
      setNewError('Comment cannot be empty or whitespace-only')
      return
    }
    try {
      await addComment(newBody)
      setNewBody('')
    } catch {
      setNewError('Failed to add comment. Please try again.')
    }
  }

  const handleEdit = async (commentId: number) => {
    setEditError(null)
    if (!editBody.trim()) {
      setEditError('Comment cannot be empty or whitespace-only')
      return
    }
    try {
      await editComment(commentId, editBody)
      setEditingId(null)
    } catch {
      setEditError('Failed to update comment.')
    }
  }

  const handleDelete = async (commentId: number) => {
    try {
      await deleteComment(commentId)
    } catch {
      // silent failure — refetch will show current state
    }
    setDeletingId(null)
  }

  if (isLoading) return <p className="text-sm text-gray-400">Loading comments…</p>

  return (
    <div className="mt-6">
      <h3 className="font-semibold text-gray-700 mb-3">Comments</h3>

      {comments.length === 0 && (
        <EmptyState message="No comments yet. Be the first to comment." />
      )}

      <ul className="space-y-3 mb-4">
        {comments.map((comment) => (
          <li key={comment.id} className="bg-gray-50 rounded-lg p-3 text-sm">
            {editingId === comment.id ? (
              <div>
                <textarea
                  className="w-full border border-gray-300 rounded p-2 text-sm resize-none"
                  rows={3}
                  value={editBody}
                  onChange={(e) => setEditBody(e.target.value)}
                />
                {editError && <p className="text-red-500 text-xs mt-1">{editError}</p>}
                <div className="flex gap-2 mt-2">
                  <button
                    onClick={() => handleEdit(comment.id)}
                    className="text-xs bg-blue-600 text-white px-3 py-1 rounded hover:bg-blue-700"
                  >
                    Save
                  </button>
                  <button
                    onClick={() => setEditingId(null)}
                    className="text-xs text-gray-500 hover:underline"
                  >
                    Cancel
                  </button>
                </div>
              </div>
            ) : (
              <>
                <div className="flex justify-between items-start mb-1">
                  <span className="font-medium text-gray-800">{comment.author.name}</span>
                  <div className="flex gap-2 text-xs text-gray-400">
                    <button
                      onClick={() => { setEditingId(comment.id); setEditBody(comment.body); setEditError(null) }}
                      className="hover:text-blue-600"
                    >
                      Edit
                    </button>
                    <button
                      onClick={() => setDeletingId(comment.id)}
                      className="hover:text-red-600"
                    >
                      Delete
                    </button>
                  </div>
                </div>
                <p className="text-gray-700">{comment.body}</p>
                <p className="text-xs text-gray-400 mt-1">
                  {new Date(comment.created_at).toLocaleString()}
                  {comment.is_edited && <span className="ml-1 italic">(edited)</span>}
                </p>
              </>
            )}
          </li>
        ))}
      </ul>

      {/* Add comment */}
      <div className="mt-4">
        <textarea
          className="w-full border border-gray-300 rounded-lg p-2 text-sm resize-none"
          rows={3}
          placeholder="Add a comment…"
          value={newBody}
          onChange={(e) => setNewBody(e.target.value)}
        />
        {newError && <p className="text-red-500 text-xs mt-1">{newError}</p>}
        <button
          onClick={handleAdd}
          className="mt-2 px-4 py-2 text-sm bg-blue-600 text-white rounded-lg hover:bg-blue-700"
        >
          Comment
        </button>
      </div>

      {deletingId !== null && (
        <ConfirmDialog
          message="Delete this comment? This cannot be undone."
          onConfirm={() => handleDelete(deletingId)}
          onCancel={() => setDeletingId(null)}
        />
      )}
    </div>
  )
}
