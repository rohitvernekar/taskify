/**
 * Single Kanban column (To Do / In Progress / In Review / Done).
 * Renders its task list and an EmptyState when the column has no tasks (FR-004).
 * Each task card exposes move and open-detail actions.
 */
import { type TaskResponse } from '../../hooks/useTasks'
import { EmptyState } from '../ui/EmptyState'
import { TaskCard } from './TaskCard'

interface KanbanColumnProps {
  column: TaskResponse['column']
  label: string
  tasks: TaskResponse[]
  onOpenTask: (task: TaskResponse) => void
  onMoveTask?: (taskId: number, targetColumn: TaskResponse['column']) => void
}

const COLUMN_COLORS: Record<TaskResponse['column'], string> = {
  todo: 'border-t-gray-400',
  in_progress: 'border-t-blue-400',
  in_review: 'border-t-yellow-400',
  done: 'border-t-green-400',
}

export function KanbanColumn({ column, label, tasks, onOpenTask, onMoveTask }: KanbanColumnProps) {
  return (
    <div className={`flex-1 min-w-0 bg-gray-50 rounded-lg border-t-4 ${COLUMN_COLORS[column]} p-3`}>
      <div className="flex items-center justify-between mb-3">
        <h3 className="font-semibold text-gray-700 text-sm">{label}</h3>
        <span className="text-xs bg-gray-200 text-gray-600 rounded-full px-2 py-0.5">
          {tasks.length}
        </span>
      </div>
      <div className="space-y-2">
        {tasks.length === 0 ? (
          <EmptyState message="No tasks here" />
        ) : (
          tasks.map((task) => (
            <TaskCard
              key={task.id}
              task={task}
              onOpen={() => onOpenTask(task)}
              onMove={onMoveTask ? (col) => onMoveTask(task.id, col) : undefined}
            />
          ))
        )}
      </div>
    </div>
  )
}
