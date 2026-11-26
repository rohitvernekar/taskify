import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import { vi } from 'vitest'
import { CommentList } from '../../src/components/tasks/CommentList'

// Mock useComments hook
vi.mock('../../src/hooks/useComments', () => ({
  useComments: vi.fn(() => ({
    comments: [
      {
        id: 1,
        task_id: 1,
        body: 'Test comment',
        author: { id: 2, name: 'Bob Kumar', role: 'engineer' },
        is_edited: false,
        created_at: '2026-11-24T10:00:00Z',
      },
      {
        id: 2,
        task_id: 1,
        body: 'Edited comment',
        author: { id: 3, name: 'Carol Santos', role: 'engineer' },
        is_edited: true,
        created_at: '2026-11-24T11:00:00Z',
      },
    ],
    isLoading: false,
    error: null,
    refetch: vi.fn(),
    addComment: vi.fn().mockResolvedValue({}),
    editComment: vi.fn().mockResolvedValue({}),
    deleteComment: vi.fn().mockResolvedValue(undefined),
  })),
}))

vi.mock('../../src/store/userStore', () => ({
  useUserStore: vi.fn((selector: (s: { currentUser: { id: number; name: string; role: string } | null }) => unknown) =>
    selector({ currentUser: { id: 1, name: 'Alice Chen', role: 'product_manager' } })
  ),
}))

describe('CommentList', () => {
  it('renders comment with author name', () => {
    render(<CommentList taskId={1} />)
    expect(screen.getByText('Bob Kumar')).toBeInTheDocument()
    expect(screen.getByText('Test comment')).toBeInTheDocument()
  })

  it('shows (edited) indicator for edited comments', () => {
    render(<CommentList taskId={1} />)
    expect(screen.getByText('(edited)')).toBeInTheDocument()
  })

  it('shows empty state when no comments', async () => {
    const { useComments } = await import('../../src/hooks/useComments')
    vi.mocked(useComments).mockReturnValueOnce({
      comments: [],
      isLoading: false,
      error: null,
      refetch: vi.fn(),
      addComment: vi.fn(),
      editComment: vi.fn(),
      deleteComment: vi.fn(),
    })
    render(<CommentList taskId={1} />)
    expect(screen.getByText(/No comments yet/i)).toBeInTheDocument()
  })

  it('shows inline validation error for whitespace-only comment', async () => {
    render(<CommentList taskId={1} />)
    const textarea = screen.getByPlaceholderText(/Add a comment/i)
    fireEvent.change(textarea, { target: { value: '   ' } })
    fireEvent.click(screen.getByText('Comment'))
    await waitFor(() => {
      expect(screen.getByText(/empty or whitespace/i)).toBeInTheDocument()
    })
  })

  it('shows confirmation dialog before delete', () => {
    render(<CommentList taskId={1} />)
    const deleteButtons = screen.getAllByText('Delete')
    fireEvent.click(deleteButtons[0])
    expect(screen.getByText(/Delete this comment/i)).toBeInTheDocument()
  })
})
