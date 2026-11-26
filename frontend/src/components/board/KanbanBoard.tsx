/**
 * Four-column Kanban board for a project.
 * Groups tasks by column value and renders them in fixed left-to-right order.
 * Must fit 1280px viewport without horizontal scroll (SC-002).
 */
import { type TaskResponse, useTasks } from '../../hooks/useTasks'
import { KanbanColumn } from './KanbanColumn'
import { LoadingSpinner } from '../ui/LoadingSpinner'

interface KanbanBoardProps {
  projectId: number
  onOpenTask: (task: TaskResponse) => void
  onMoveTask?: (taskId: number, targetColumn: TaskResponse['column']) => void
}

const COLUMNS: { key: TaskResponse['column']; label: string }[] = [
  { key: 'todo', label: 'To Do' },
  { key: 'in_progress', label: 'In Progress' },
  { key: 'in_review', label: 'In Review' },
  { key: 'done', label: 'Done' },
]

export function KanbanBoard({ projectId, onOpenTask, onMoveTask }: KanbanBoardProps) {
  const { tasks, isLoading, error } = useTasks(projectId)

  if (isLoading) {
    return <LoadingSpinner message="Loading board…" />
  }

  if (error) {
    return (
      <div className="flex items-center justify-center h-64 text-red-500">
        {error}
      </div>
    )
  }

  const tasksByColumn = COLUMNS.reduce<Record<string, TaskResponse[]>>(
    (acc, { key }) => {
      acc[key] = tasks.filter((t) => t.column === key)
      return acc
    },
    {}
  )

  return (
    <div className="flex gap-4 overflow-x-auto min-h-[400px]">
      {COLUMNS.map(({ key, label }) => (
        <KanbanColumn
          key={key}
          column={key}
          label={label}
          tasks={tasksByColumn[key] ?? []}
          onOpenTask={onOpenTask}
          onMoveTask={onMoveTask}
        />
      ))}
    </div>
  )
}
