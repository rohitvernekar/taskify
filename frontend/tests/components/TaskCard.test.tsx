import { render, screen } from '@testing-library/react'
import { TaskCard } from '../../src/components/board/TaskCard'

const mockTask = {
  id: 1,
  project_id: 1,
  title: 'Implement auth flow',
  description: null,
  column: 'todo' as const,
  assignee: { id: 3, name: 'Carol Santos', role: 'engineer' },
  creator: { id: 1, name: 'Alice Chen', role: 'product_manager' },
  created_at: '2026-11-24T09:00:00Z',
}

describe('TaskCard', () => {
  it('renders task title', () => {
    render(<TaskCard task={mockTask} onOpen={vi.fn()} />)
    expect(screen.getByText('Implement auth flow')).toBeInTheDocument()
  })

  it('renders assignee name', () => {
    render(<TaskCard task={mockTask} onOpen={vi.fn()} />)
    expect(screen.getByText(/Carol Santos/)).toBeInTheDocument()
  })

  it('renders creator name', () => {
    render(<TaskCard task={mockTask} onOpen={vi.fn()} />)
    expect(screen.getByText(/Alice Chen/)).toBeInTheDocument()
  })

  it('does not open detail view by default', () => {
    const onOpen = vi.fn()
    render(<TaskCard task={mockTask} onOpen={onOpen} />)
    expect(onOpen).not.toHaveBeenCalled()
  })
})
