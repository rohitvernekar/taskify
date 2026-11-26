import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
// Configure the generated API client (interceptors) before any component renders.
import './lib/apiClient'
import './index.css'
import { App } from './App'

const root = document.getElementById('root')
if (!root) throw new Error('Root element not found')

createRoot(root).render(
  <StrictMode>
    <App />
  </StrictMode>
)
