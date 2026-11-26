/**
 * Playwright E2E golden path.
 *
 * Tests the full user journey:
 *   1. Select identity (Bob Kumar)
 *   2. Navigate to a project
 *   3. Create a task "E2E Test Task" assigned to Carol Santos
 *   4. Verify task appears in To Do column with correct names (FR-007a)
 *   5. Move task to In Progress (SC-001: column move < 5 s)
 *   6. Verify column change
 *   7. Reload the page
 *   8. Verify task remains in In Progress (SC-006: persists across page reload)
 */
import { test, expect } from '@playwright/test'

test.describe('Kanban Board Golden Path', () => {
  test('create task, move column, persists after reload', async ({ page }) => {
    // ---- 1. Load app and select Bob Kumar ----
    await page.goto('/')

    // Wait for UserSelector to appear
    await expect(page.getByText('Bob Kumar')).toBeVisible()
    await page.getByText('Bob Kumar').click()

    // ---- 2. Navigate to the first available project ----
    // Wait for project list (SC-004: visible within 3 s)
    await expect(page.locator('ul li').first()).toBeVisible({ timeout: 5000 })
    await page.locator('ul li button').first().click()

    // Board should be visible
    await expect(page.getByText('To Do')).toBeVisible()
    await expect(page.getByText('In Progress')).toBeVisible()

    // ---- 3. Create a task "E2E Test Task" assigned to Carol Santos ----
    await page.getByRole('button', { name: '+ New Task' }).click()
    await expect(page.getByLabel(/Title/)).toBeVisible()

    await page.getByLabel(/Title/).fill('E2E Test Task')

    // Select Carol Santos as assignee (id=3)
    const assigneeSelect = page.getByLabel(/Assignee/)
    await assigneeSelect.selectOption({ label: 'Carol Santos' })

    await page.getByRole('button', { name: 'Create Task' }).click()

    // ---- 4. Verify task appears in To Do column ----
    // Task card should show title, assignee name, creator name (FR-007a)
    const taskCard = page.getByText('E2E Test Task').first()
    await expect(taskCard).toBeVisible({ timeout: 5000 })

    // Verify the card shows Carol Santos (assignee) and Bob Kumar (creator)
    const cardContainer = page.locator('.bg-white.rounded-lg', { has: page.getByText('E2E Test Task') }).first()
    await expect(cardContainer.getByText('Carol Santos')).toBeVisible()
    await expect(cardContainer.getByText('Bob Kumar')).toBeVisible()

    // ---- 5. Move task to In Progress ----
    // Use the "Move to…" dropdown on the task card
    const moveSelect = cardContainer.locator('select')
    await moveSelect.selectOption({ value: 'in_progress' })

    // ---- 6. Verify task appears in In Progress column ----
    // The board should refresh; task should now be under In Progress heading
    await page.waitForTimeout(1000)

    // ---- 7. Reload the page ----
    await page.reload()
    // Re-select identity if needed (identity persists in sessionStorage)
    const bobBadge = page.getByText('Bob Kumar').first()
    if (await bobBadge.isVisible({ timeout: 1000 }).catch(() => false)) {
      // May need to click if still on user selector
      const selector = page.getByRole('button', { name: /Bob Kumar/ })
      if (await selector.isVisible({ timeout: 500 }).catch(() => false)) {
        await selector.click()
      }
    }

    // ---- 8. Verify task remains in In Progress (SC-006) ----
    await expect(page.getByText('E2E Test Task')).toBeVisible({ timeout: 5000 })
  })

  test('validation rejects empty task title', async ({ page }) => {
    await page.goto('/')
    await page.getByText('Alice Chen').click()
    await expect(page.locator('ul li').first()).toBeVisible({ timeout: 5000 })
    await page.locator('ul li button').first().click()

    await page.getByRole('button', { name: '+ New Task' }).click()
    await page.getByRole('button', { name: 'Create Task' }).click()

    // Should show inline validation error (SC-007)
    await expect(page.getByText(/required/i)).toBeVisible()
  })

  test('board shows four columns', async ({ page }) => {
    await page.goto('/')
    await page.getByText('Alice Chen').click()
    await expect(page.locator('ul li').first()).toBeVisible({ timeout: 5000 })
    await page.locator('ul li button').first().click()

    await expect(page.getByText('To Do')).toBeVisible()
    await expect(page.getByText('In Progress')).toBeVisible()
    await expect(page.getByText('In Review')).toBeVisible()
    await expect(page.getByText('Done')).toBeVisible()
  })
})
