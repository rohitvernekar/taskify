import { render, screen, fireEvent } from '@testing-library/react'
import { vi } from 'vitest'
import { TaskForm } from '../../src/components/tasks/TaskForm'

vi.mock('../../src/store/userStore', () => ({
  useUserStore: vi.fn((selector: (s: { currentUser: { id: number; name: string; role: string } | null }) => unknown) =>
    selector({ currentUser: { id: 1, name: 'Alice Chen', role: 'product_manager' } })
  ),
}))

describe('TaskForm', () => {
  it('renders title, description, and assignee fields', () => {
    render(<TaskForm projectId={1} onSuccess={vi.fn()} onCancel={vi.fn()} />)
    expect(screen.getByLabelText(/title/i)).toBeInTheDocument()
    expect(screen.getByLabelText(/description/i)).toBeInTheDocument()
    expect(screen.getByLabelText(/assignee/i)).toBeInTheDocument()
  })

  it('shows inline error when title is empty on submit', async () => {
    render(<TaskForm projectId={1} onSuccess={vi.fn()} onCancel={vi.fn()} />)
    fireEvent.click(screen.getByRole('button', { name: /create/i }))
    expect(await screen.findByText(/title is required/i)).toBeInTheDocument()
  })

  it('description field is optional', () => {
    render(<TaskForm projectId={1} onSuccess={vi.fn()} onCancel={vi.fn()} />)
    const desc = screen.getByLabelText(/description/i)
    expect(desc).not.toHaveAttribute('required')
  })
})
