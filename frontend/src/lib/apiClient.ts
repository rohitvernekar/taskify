/**
 * Configures the @hey-api/openapi-ts generated client for all API calls.
 *
 * This module MUST be imported (side-effect import) in main.tsx before any
 * component is rendered, so interceptors are in place before the first request.
 *
 * Responsibilities (T086):
 * - Inject X-User-Id header on every request where a user identity is set.
 * - Clear stale identity on 401 responses so the UserSelector gate re-appears.
 */
import { client } from '../client/services.gen'
import { useUserStore } from '../store/userStore'

// Inject X-User-Id on every outgoing request when an identity is selected.
client.interceptors.request.use((request) => {
  const { currentUser } = useUserStore.getState()
  if (currentUser !== null) {
    request.headers.set('X-User-Id', String(currentUser.id))
  }
  return request
})

// Clear stale user identity on 401 so the UserSelector gate is shown again.
client.interceptors.response.use((response) => {
  if (response.status === 401) {
    useUserStore.getState().clearCurrentUser()
  }
  return response
})

/**
 * Extract a human-readable error message from a FastAPI 422 / error response.
 * Falls back to a generic message if the response body cannot be parsed.
 */
export async function extractApiError(response: Response): Promise<string> {
  try {
    const body = await response.clone().json() as { detail?: string | { msg: string }[] }
    if (typeof body.detail === 'string') return body.detail
    if (Array.isArray(body.detail) && body.detail.length > 0) {
      return body.detail.map((d) => d.msg).join('; ')
    }
  } catch {
    // ignore JSON parse errors
  }
  return `Request failed (HTTP ${response.status})`
}
