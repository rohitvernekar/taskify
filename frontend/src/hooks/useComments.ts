/**
 * Hook for managing comments on a task.
 * Uses the @hey-api/openapi-ts generated client for type-safe API calls.
 * X-User-Id is injected automatically by the apiClient.ts interceptor.
 */
import { useEffect, useState, useCallback } from 'react'
import type { CommentResponse, UserResponse } from '../client'
import {
  listCommentsApiV1TasksTaskIdCommentsGet,
  createCommentApiV1TasksTaskIdCommentsPost,
  updateCommentApiV1CommentsCommentIdPatch,
  deleteCommentApiV1CommentsCommentIdDelete,
} from '../client'

// Re-export generated types so existing component imports remain stable.
export type { CommentResponse }

/** Alias kept for backward compatibility with components that import CommentAuthor. */
export type CommentAuthor = UserResponse

interface UseCommentsResult {
  comments: CommentResponse[]
  isLoading: boolean
  error: string | null
  refetch: () => void
  addComment: (body: string) => Promise<CommentResponse>
  editComment: (commentId: number, body: string) => Promise<CommentResponse>
  deleteComment: (commentId: number) => Promise<void>
}

export function useComments(taskId: number): UseCommentsResult {
  const [comments, setComments] = useState<CommentResponse[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [tick, setTick] = useState(0)

  useEffect(() => {
    setIsLoading(true)

    async function load() {
      const { data, error: apiError } = await listCommentsApiV1TasksTaskIdCommentsGet({
        path: { task_id: taskId },
      })
      if (apiError || !data) {
        setError('Could not load comments.')
      } else {
        setComments(data)
      }
      setIsLoading(false)
    }

    load().catch(() => {
      setError('Could not load comments.')
      setIsLoading(false)
    })
  }, [taskId, tick])

  const addComment = useCallback(
    async (body: string): Promise<CommentResponse> => {
      const { data, error: apiError } = await createCommentApiV1TasksTaskIdCommentsPost({
        path: { task_id: taskId },
        body: { body },
      })
      if (apiError || !data) {
        throw new Error(
          typeof apiError?.detail === 'string'
            ? apiError.detail
            : JSON.stringify(apiError?.detail ?? 'Failed to add comment'),
        )
      }
      setTick((t) => t + 1)
      return data
    },
    [taskId],
  )

  const editComment = useCallback(
    async (commentId: number, body: string): Promise<CommentResponse> => {
      const { data, error: apiError } = await updateCommentApiV1CommentsCommentIdPatch({
        path: { comment_id: commentId },
        body: { body },
      })
      if (apiError || !data) {
        throw new Error(
          typeof apiError?.detail === 'string'
            ? apiError.detail
            : JSON.stringify(apiError?.detail ?? 'Failed to update comment'),
        )
      }
      setTick((t) => t + 1)
      return data
    },
    [],
  )

  const deleteComment = useCallback(async (commentId: number): Promise<void> => {
    const { error: apiError } = await deleteCommentApiV1CommentsCommentIdDelete({
      path: { comment_id: commentId },
    })
    if (apiError) {
      throw new Error('Failed to delete comment')
    }
    setTick((t) => t + 1)
  }, [])

  const refetch = useCallback(() => setTick((t) => t + 1), [])

  return { comments, isLoading, error, refetch, addComment, editComment, deleteComment }
}
