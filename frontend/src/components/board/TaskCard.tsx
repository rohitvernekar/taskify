/**
 * Task card shown in a Kanban column.
 * Displays title, assignee name, and creator name per FR-007a.
 */
import { type TaskResponse } from '../../hooks/useTasks'

interface TaskCardProps {
  task: TaskResponse
  onOpen: () => void
  onMove?: (column: TaskResponse['column']) => void
}

const COLUMN_LABELS: Record<TaskResponse['column'], string> = {
  todo: 'To Do',
  in_progress: 'In Progress',
  in_review: 'In Review',
  done: 'Done',
}

const ALL_COLUMNS: TaskResponse['column'][] = ['todo', 'in_progress', 'in_review', 'done']

export function TaskCard({ task, onOpen, onMove }: TaskCardProps) {
  const otherColumns = ALL_COLUMNS.filter((c) => c !== task.column)

  return (
    <div
      className="bg-white rounded-lg shadow-sm border border-gray-200 p-3 hover:shadow-md transition-shadow cursor-pointer"
      onClick={onOpen}
    >
      <p className="font-medium text-gray-900 text-sm mb-2">{task.title}</p>
      <div className="flex flex-col gap-1 text-xs text-gray-500">
        <span>👤 {task.assignee.name}</span>
        <span>✏️ {task.creator.name}</span>
      </div>
      {onMove && (
        <div className="mt-2 pt-2 border-t border-gray-100" onClick={(e) => e.stopPropagation()}>
          <select
            className="w-full text-xs border border-gray-200 rounded px-1 py-1 text-gray-600"
            defaultValue=""
            onChange={(e) => {
              if (e.target.value) {
                onMove(e.target.value as TaskResponse['column'])
                e.target.value = ''
              }
            }}
          >
            <option value="" disabled>Move to…</option>
            {otherColumns.map((c) => (
              <option key={c} value={c}>{COLUMN_LABELS[c]}</option>
            ))}
          </select>
        </div>
      )}
    </div>
  )
}
