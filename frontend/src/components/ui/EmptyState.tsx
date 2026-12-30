/**
 * Generic empty-state display used in Kanban columns with no tasks
 * and in the comment thread when a task has no comments.
 */
interface EmptyStateProps {
  message: string
}

export function EmptyState({ message }: EmptyStateProps) {
  return (
    <div className="flex flex-col items-center justify-center py-12 text-gray-400">
      <div className="text-4xl mb-3">📭</div>
      <p className="text-sm text-center">{message}</p>
    </div>
  )
}
