/**
 * Board page — renders the Kanban board for a project.
 * Wires: task creation, column moves, task detail modal.
 * Mutation calls use the generated @hey-api/client-fetch service functions;
 * X-User-Id is injected by the apiClient.ts interceptor.
 */
import { useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { KanbanBoard } from '../components/board/KanbanBoard'
import { TaskDetail } from '../components/tasks/TaskDetail'
import { TaskForm } from '../components/tasks/TaskForm'
import { type TaskResponse } from '../hooks/useTasks'
import { useUserStore } from '../store/userStore'
import {
  updateTaskApiV1TasksTaskIdPatch,
  getTaskApiV1TasksTaskIdGet,
} from '../client'

export function BoardPage() {
  const { projectId } = useParams<{ projectId: string }>()
  const navigate = useNavigate()
  const currentUser = useUserStore((s) => s.currentUser)

  const [selectedTask, setSelectedTask] = useState<TaskResponse | null>(null)
  const [showTaskForm, setShowTaskForm] = useState(false)
  const [boardTick, setBoardTick] = useState(0)

  if (!projectId) {
    return <div>Invalid project</div>
  }

  const id = parseInt(projectId, 10)
  if (isNaN(id)) {
    navigate('/')
    return null
  }

  const refreshBoard = () => setBoardTick((t) => t + 1)

  const handleMoveTask = async (taskId: number, targetColumn: TaskResponse['column']) => {
    if (currentUser === null) return
    await updateTaskApiV1TasksTaskIdPatch({
      path: { task_id: taskId },
      body: { column: targetColumn },
    })
    refreshBoard()
  }

  const handleUpdateTask = async (
    taskId: number,
    data: { title?: string; description?: string | null; assignee_id?: number; column?: string },
  ) => {
    if (currentUser === null) return
    await updateTaskApiV1TasksTaskIdPatch({
      path: { task_id: taskId },
      body: data as Parameters<typeof updateTaskApiV1TasksTaskIdPatch>[0]['body'],
    })
    refreshBoard()
    // Refresh the selected task data to reflect inline edits
    if (selectedTask) {
      const { data: updated } = await getTaskApiV1TasksTaskIdGet({
        path: { task_id: taskId },
      })
      if (updated) setSelectedTask(updated as unknown as TaskResponse)
    }
  }

  return (
    <main className="max-w-screen-xl mx-auto px-4 py-8">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <button
            onClick={() => navigate('/')}
            className="text-sm text-blue-600 hover:underline"
          >
            ← Projects
          </button>
          <h1 className="text-xl font-bold text-gray-900">Board</h1>
        </div>
        <button
          onClick={() => setShowTaskForm(true)}
          className="px-4 py-2 text-sm text-white bg-blue-600 rounded-lg hover:bg-blue-700"
        >
          + New Task
        </button>
      </div>

      <KanbanBoard
        key={boardTick}
        projectId={id}
        onOpenTask={(task) => setSelectedTask(task)}
        onMoveTask={handleMoveTask}
      />

      {showTaskForm && (
        <div className="fixed inset-0 bg-black bg-opacity-40 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-xl shadow-xl w-full max-w-md p-6">
            <div className="flex items-center justify-between mb-5">
              <h2 className="text-lg font-bold text-gray-900">New Task</h2>
              <button
                onClick={() => setShowTaskForm(false)}
                className="text-gray-400 hover:text-gray-600 text-xl"
                aria-label="Close"
              >
                ✕
              </button>
            </div>
            <TaskForm
              projectId={id}
              onSuccess={() => {
                setShowTaskForm(false)
                refreshBoard()
              }}
              onCancel={() => setShowTaskForm(false)}
            />
          </div>
        </div>
      )}

      {selectedTask && (
        <TaskDetail
          task={selectedTask}
          onClose={() => {
            setSelectedTask(null)
            refreshBoard()
          }}
          onUpdate={handleUpdateTask}
        />
      )}
    </main>
  )
}
