/**
 * Task creation/edit form.
 * X-User-Id is injected automatically by the apiClient.ts interceptor.
 * FR-004/FR-010: title required max 100; description optional max 2000; assignee required.
 */
import { useState } from 'react'
import { useUserStore } from '../../store/userStore'
import { useUsers } from '../../hooks/useUsers'
import { createTaskApiV1ProjectsProjectIdTasksPost, updateTaskApiV1TasksTaskIdPatch } from '../../client'
import type { TaskResponse } from '../../hooks/useTasks'

interface TaskFormProps {
  projectId: number
  task?: TaskResponse
  onSuccess: (task: TaskResponse) => void
  onCancel: () => void
}

export function TaskForm({ projectId, task, onSuccess, onCancel }: TaskFormProps) {
  const currentUser = useUserStore((s) => s.currentUser)
  const { users } = useUsers()
  const [title, setTitle] = useState(task?.title ?? '')
  const [description, setDescription] = useState(task?.description ?? '')
  const [assigneeId, setAssigneeId] = useState<number>(task?.assignee.id ?? 1)
  const [titleError, setTitleError] = useState<string | null>(null)
  const [submitting, setSubmitting] = useState(false)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setTitleError(null)

    if (!title.trim()) {
      setTitleError('Title is required')
      return
    }
    if (title.trim().length > 100) {
      setTitleError('Title must be 100 characters or fewer')
      return
    }

    if (currentUser === null) return

    setSubmitting(true)
    try {
      const body = {
        title: title.trim(),
        description: description.trim() || null,
        assignee_id: assigneeId,
      }

      let result: TaskResponse | undefined
      if (task) {
        const { data, error: apiError } = await updateTaskApiV1TasksTaskIdPatch({
          path: { task_id: task.id },
          body,
        })
        if (apiError || !data) throw new Error('Failed')
        result = data
      } else {
        const { data, error: apiError } = await createTaskApiV1ProjectsProjectIdTasksPost({
          path: { project_id: projectId },
          body,
        })
        if (apiError || !data) throw new Error('Failed')
        result = data
      }

      onSuccess(result)
    } catch {
      setTitleError('Failed to save task. Please try again.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label htmlFor="task-title" className="block text-sm font-medium text-gray-700">
          Title <span className="text-red-500">*</span>
        </label>
        <input
          id="task-title"
          type="text"
          maxLength={100}
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          className="mt-1 w-full border border-gray-300 rounded-lg px-3 py-2 text-sm"
        />
        {titleError && <p className="text-red-500 text-xs mt-1">{titleError}</p>}
      </div>

      <div>
        <label htmlFor="task-description" className="block text-sm font-medium text-gray-700">
          Description
        </label>
        <textarea
          id="task-description"
          maxLength={2000}
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          rows={3}
          className="mt-1 w-full border border-gray-300 rounded-lg px-3 py-2 text-sm resize-none"
        />
      </div>

      <div>
        <label htmlFor="task-assignee" className="block text-sm font-medium text-gray-700">
          Assignee <span className="text-red-500">*</span>
        </label>
        <select
          id="task-assignee"
          value={assigneeId}
          onChange={(e) => setAssigneeId(Number(e.target.value))}
          className="mt-1 w-full border border-gray-300 rounded-lg px-3 py-2 text-sm"
        >
          {users.map((u) => (
            <option key={u.id} value={u.id}>{u.name}</option>
          ))}
        </select>
      </div>

      <div className="flex justify-end gap-3 pt-2">
        <button type="button" onClick={onCancel} className="px-4 py-2 text-sm text-gray-600 border border-gray-300 rounded-lg hover:bg-gray-50">
          Cancel
        </button>
        <button
          type="submit"
          disabled={submitting}
          className="px-4 py-2 text-sm text-white bg-blue-600 rounded-lg hover:bg-blue-700 disabled:opacity-50"
        >
          {task ? 'Save Changes' : 'Create Task'}
        </button>
      </div>
    </form>
  )
}
