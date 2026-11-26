/**
 * Accessible loading spinner used during data fetching.
 * Prevents blank flash on first load (T087).
 */
interface LoadingSpinnerProps {
  message?: string
}

export function LoadingSpinner({ message = 'Loading…' }: LoadingSpinnerProps) {
  return (
    <div className="flex flex-col items-center justify-center py-16 gap-3" aria-busy="true" aria-label={message}>
      <div className="w-8 h-8 border-4 border-blue-200 border-t-blue-600 rounded-full animate-spin" />
      <p className="text-sm text-gray-400">{message}</p>
    </div>
  )
}
