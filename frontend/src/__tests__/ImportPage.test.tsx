/**
 * ImportPage component tests
 * Run with: npm test
 */

import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import ImportPage from '../pages/ImportPage'
import * as dealsApi from '../api/deals'

// Mock the API
vi.mock('../api/deals')

describe('ImportPage', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('should render import form', () => {
    render(<ImportPage />)
    
    expect(screen.getByText('Import Deals')).toBeInTheDocument()
    expect(screen.getByPlaceholderText(/paste json/i)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /import deals/i })).toBeInTheDocument()
  })

  it('should disable import button when input is empty', () => {
    render(<ImportPage />)
    
    const importButton = screen.getByRole('button', { name: /import deals/i })
    expect(importButton).toBeDisabled()
  })

  it('should enable import button when input has content', async () => {
    const user = userEvent.setup()
    render(<ImportPage />)
    
    const textarea = screen.getByPlaceholderText(/paste json/i)
    await user.type(textarea, '[{"tenant": "Test"}]')
    
    const importButton = screen.getByRole('button', { name: /import deals/i })
    expect(importButton).not.toBeDisabled()
  })

  it('should show success message after successful import', async () => {
    const user = userEvent.setup()
    const mockImport = vi.spyOn(dealsApi, 'importDeals').mockResolvedValue({
      imported: 2,
      skipped: 0,
      errors: [],
    })

    render(<ImportPage />)
    
    const textarea = screen.getByPlaceholderText(/paste json/i)
    await user.type(textarea, '[{"tenant": "Test", "address": "123 Main St"}]')
    
    const importButton = screen.getByRole('button', { name: /import deals/i })
    await user.click(importButton)

    await waitFor(() => {
      expect(screen.getByText(/import results/i)).toBeInTheDocument()
      expect(screen.getByText('2')).toBeInTheDocument() // Imported count
    })

    expect(mockImport).toHaveBeenCalledTimes(1)
  })

  it('should show error message when import fails', async () => {
    const user = userEvent.setup()
    const mockImport = vi.spyOn(dealsApi, 'importDeals').mockRejectedValue(
      new Error('Network error')
    )

    render(<ImportPage />)
    
    const textarea = screen.getByPlaceholderText(/paste json/i)
    await user.type(textarea, '[{"tenant": "Test"}]')
    
    const importButton = screen.getByRole('button', { name: /import deals/i })
    await user.click(importButton)

    await waitFor(() => {
      expect(screen.getByText(/error/i)).toBeInTheDocument()
    })
  })

  it('should display import errors', async () => {
    const user = userEvent.setup()
    const mockImport = vi.spyOn(dealsApi, 'importDeals').mockResolvedValue({
      imported: 0,
      skipped: 2,
      errors: [
        { index: 0, error: 'Invalid size' },
        { index: 1, error: 'Missing tenant' },
      ],
    })

    render(<ImportPage />)
    
    const textarea = screen.getByPlaceholderText(/paste json/i)
    await user.type(textarea, '[{"tenant": "Test"}]')
    
    const importButton = screen.getByRole('button', { name: /import deals/i })
    await user.click(importButton)

    await waitFor(() => {
      expect(screen.getByText(/errors/i)).toBeInTheDocument()
      expect(screen.getByText(/invalid size/i)).toBeInTheDocument()
      expect(screen.getByText(/missing tenant/i)).toBeInTheDocument()
    })
  })

  it('should handle invalid JSON', async () => {
    const user = userEvent.setup()
    render(<ImportPage />)
    
    const textarea = screen.getByPlaceholderText(/paste json/i)
    await user.type(textarea, 'invalid json{')
    
    const importButton = screen.getByRole('button', { name: /import deals/i })
    await user.click(importButton)

    await waitFor(() => {
      expect(screen.getByText(/error/i)).toBeInTheDocument()
    })
  })
})

