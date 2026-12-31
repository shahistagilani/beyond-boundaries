import { expect, test } from '@playwright/test'

test('home search reaches explore', async ({ page }) => {
  await page.goto('/')
  await expect(page.getByRole('heading', { name: 'Find the opportunity that takes you beyond boundaries.' })).toBeVisible()
  await page.getByLabel('Search for an opportunity').fill('law internship')
  await page.getByRole('button', { name: 'Search' }).click()
  await expect(page).toHaveURL(/\/explore\?q=law/)
  await expect(page.getByRole('heading', { name: 'Open opportunities that match your search' })).toBeVisible()
  await expect(page.getByText(/Results for “law internship”/)).toBeVisible()
  await expect(page.getByRole('link', { name: 'Back to search' })).toBeVisible()
  await expect(page.getByLabel('Search for an opportunity')).toHaveCount(0)
  await page.getByRole('link', { name: 'Back to search' }).click()
  await expect(page).toHaveURL(/\/\?q=law(\+|%20)internship#search/)
  await expect(page.getByLabel('Search for an opportunity')).toHaveValue('law internship')
  await expect(page.getByLabel('Search for an opportunity')).toBeFocused()
})

test('detail page has back navigation and no placeholder art', async ({ page }) => {
  await page.goto('/opportunities/nalsa-internship')
  await expect(page.getByRole('heading', { name: 'NALSA Law Internship Programme' })).toBeVisible()
  await expect(page.getByRole('button', { name: 'Back to Explore' })).toBeVisible()
  await expect(page.getByRole('link', { name: 'Apply on the official site' })).toBeVisible()
  await expect(page.getByText('Deadline: Check official site')).toBeVisible()
  await expect(page.locator('img[alt*="illustration"]')).toHaveCount(0)
})

test('about, submit, and guide pages load', async ({ page }) => {
  await page.goto('/about')
  await expect(page.getByRole('heading', { name: 'Opportunity, not ability, is the gap' })).toBeVisible()
  await expect(page.getByRole('link', { name: 'Explore opportunities' })).toBeVisible()
  await page.goto('/submit')
  await expect(page.getByRole('heading', { name: 'Know an opportunity we missed?' })).toBeVisible()
  await expect(page.getByText(/not sent automatically/)).toBeVisible()
  await page.goto('/guide')
  await expect(page.getByRole('heading', { name: 'Talk to the guide', level: 1 })).toBeVisible()
  await expect(page.getByRole('heading', { name: 'Talk to the guide' })).toHaveCount(1)
  await expect(page.getByRole('status')).toHaveText('The guide is coming soon.')
  await expect(page.getByLabel('Ask the guide')).toBeDisabled()
})

test('privacy page loads directly and is linked from the footer', async ({ page }) => {
  await page.goto('/privacy')
  await expect(page.getByRole('heading', { name: 'Privacy policy', level: 1 })).toBeVisible()
  await expect(page.getByText('Last updated: 31 December 2026')).toBeVisible()
  await expect(page.getByText('Administrators sign in only with Google, through Neon Auth.')).toBeVisible()
  await expect(page.getByText(/email address and password/)).toHaveCount(0)
  await expect(page.getByRole('link', { name: 'Google API Services User Data Policy' })).toHaveAttribute(
    'href',
    'https://developers.google.com/terms/api-services-user-data-policy',
  )
  await expect(page).toHaveTitle(/Privacy/)
  await page.goto('/admin')
  await expect(page.getByRole('contentinfo').getByRole('link', { name: 'Privacy' })).toHaveAttribute('href', '/privacy')
})

test('public pages show the fact strip and hand-drawn touches', async ({ page }) => {
  await page.goto('/')
  await expect(page.locator('.fact-strip')).toContainText('Free to use · No sign-up · Official links only · Nothing about you is stored')
  await expect(page.locator('.doodle-underline')).toHaveCount(1)
  await expect(page.getByRole('button', { name: 'Search' })).toBeVisible()
  await expect(page.locator('.doodle-arrow')).toHaveCount(1)

  await page.goto('/explore')
  await expect(page.getByRole('heading', { name: 'Find an opportunity that fits you' })).toBeVisible()
  await expect(page.locator('.doodle-underline')).toHaveCount(1)
  await expect(page.locator('.fact-strip')).toContainText('Free to use · No sign-up · Official links only · Nothing about you is stored')

  await page.goto('/opportunities/nalsa-internship')
  await expect(page.getByText(/Verified · /)).toBeVisible()
  await expect(page.getByRole('link', { name: 'Apply on the official site' })).toBeVisible()
  await expect(page.locator('.verified-stamp')).toBeVisible()

  await page.goto('/admin')
  await expect(page.locator('.fact-strip')).toHaveCount(0)
})

test('header nav is About, Explore, and Talk to the guide', async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 })
  await page.goto('/')
  const headerNav = page.getByRole('navigation', { name: 'Primary' })
  await expect(headerNav.getByRole('link', { name: 'About' })).toBeVisible()
  await expect(headerNav.getByRole('link', { name: 'Explore' })).toBeVisible()
  await expect(headerNav.getByRole('link', { name: 'Talk to the guide' })).toBeVisible()
  await expect(headerNav.getByRole('link', { name: 'Submit' })).toHaveCount(0)
  await headerNav.getByRole('link', { name: 'Talk to the guide' }).click()
  await expect(page).toHaveURL(/\/guide$/)

  await page.setViewportSize({ width: 390, height: 844 })
  await page.goto('/')
  const header = page.locator('header')
  const overflow = await header.evaluate((node) => node.scrollWidth - node.clientWidth)
  expect(overflow).toBeLessThanOrEqual(1)
  await page.getByRole('button', { name: 'Open menu' }).click()
  await expect(page.getByRole('navigation', { name: 'Primary' }).getByRole('link', { name: 'Talk to the guide' })).toBeVisible()
  await expect(page.getByRole('contentinfo').getByRole('link', { name: 'Submit an opportunity' })).toBeVisible()
  await expect(page.getByRole('contentinfo').getByRole('link', { name: 'Talk to the guide' })).toBeVisible()
  await expect(page.getByRole('contentinfo').getByRole('link', { name: 'Privacy' })).toBeVisible()
})

test('admin sign-in is shown when signed out', async ({ page }) => {
  await page.goto('/admin')
  await expect(page.getByRole('heading', { name: 'Sign in to review the catalogue' })).toBeVisible({ timeout: 15_000 })
  await expect(page.getByText('Admins sign in with Google.')).toBeVisible()
  await expect(page.getByRole('button', { name: 'Continue with Google' })).toBeVisible()
  await expect(page.getByLabel('Email')).toHaveCount(0)
  await expect(page.getByLabel('Password')).toHaveCount(0)
  await expect(page.getByRole('button', { name: 'Sign in' })).toHaveCount(0)
  await expect(page.getByRole('button', { name: 'Need an account? Sign up' })).toHaveCount(0)
})

test('Drafty page keeps the review queue link and shows a mocked draft', async ({ page }) => {
  await page.route('**/get-session', async (route) => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({
        session: { token: 'test-admin-token' },
        user: { email: 'admin@example.com', name: 'Admin' },
      }),
    })
  })
  await page.route('**/api/v1/admin/agent/chat', async (route) => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({
        thread_id: 'thread-test',
        reply: 'I drafted TEST-Drafty preview. Check the fields before you save.',
        waiting_for_confirmation: true,
        duplicates: [],
        dropped_fields: [],
        draft: {
          id: '22222222-2222-2222-2222-222222222222',
          slug: 'test-drafty-preview',
          title: 'TEST-Drafty preview',
          summary: 'A mocked draft.',
          official_url: 'https://example.com/test-drafty-preview',
          category: { code: 'scholarship', label: 'Scholarship' },
          status: { code: 'draft', label: 'Draft' },
          women_only: false,
          is_rolling: false,
          is_verified: false,
          is_open: true,
        },
      }),
    })
  })
  await page.goto('/admin/agent')
  await expect(page.getByRole('heading', { name: "Hey, I'm Drafty, your agent." })).toBeVisible({ timeout: 15_000 })
  await expect(page.getByRole('link', { name: 'Back to Review Queue' })).toHaveAttribute('href', '/admin')
  await expect(page.getByText('No messages yet.')).toHaveCount(0)
  const labels = await page.locator('form label').allTextContents()
  expect(labels[0]).toContain('Official link (best source)')
  expect(labels[1]).toContain('Notes (optional)')
  await expect(page.getByText('Paste the official page. Drafty reads it first.')).toBeVisible()
  await page.getByRole('textbox', { name: /Official link/ }).fill('https://example.com/test-drafty-preview')
  await page.getByRole('button', { name: 'Ask Drafty' }).click()
  await expect(page.getByText('I drafted TEST-Drafty preview. Check the fields before you save.')).toBeVisible()
  await expect(page.getByRole('button', { name: 'Save draft' })).toBeVisible()
  await expect(page.getByRole('button', { name: 'Edit draft' })).toBeVisible()
  await expect(page.getByRole('button', { name: 'Admin view' })).toBeVisible()
  await expect(page.getByRole('button', { name: 'Student view' })).toBeVisible()
})

test('admin queue renders with a mocked session', async ({ page }) => {
  await page.route('**/get-session', async (route) => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({
        session: { token: 'test-admin-token' },
        user: { email: 'admin@example.com', name: 'Admin' },
      }),
    })
  })
  await page.route('**/api/v1/admin/opportunities**', async (route) => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({
        items: [
          {
            id: '11111111-1111-1111-1111-111111111111',
            slug: 'mock-draft',
            title: 'Mock Draft Opportunity',
            offered_by: 'Mock Org',
            official_url: 'https://example.com/mock',
            application_deadline: null,
            created_at: '2026-12-30T00:00:00Z',
            category: { code: 'scholarship', label: 'Scholarship' },
            status: { code: 'draft', label: 'Draft' },
          },
        ],
        total: 1,
        page: 1,
        page_size: 100,
      }),
    })
  })
  await page.route('**/api/v1/admin/opportunities/**/duplicates', async (route) => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({ items: [] }),
    })
  })
  await page.goto('/admin')
  await expect(page.getByRole('heading', { name: 'Mock Draft Opportunity' })).toBeVisible({ timeout: 15_000 })
  await expect(page.getByRole('button', { name: 'Drafts' })).toBeVisible()
})
