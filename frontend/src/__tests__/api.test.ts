/**
 * API client tests
 * Run with: npm test
 */

import { describe, it, expect, vi, beforeEach } from 'vitest'
import axios from 'axios'
import { importDeals, getDeals, getMarketSummary } from '../api/deals'
import { RawDeal, DealListResponse, MarketSummaryResponse } from '../types'

// Mock axios
vi.mock('axios')
const mockedAxios = axios as unknown as {
  create: ReturnType<typeof vi.fn>
  post: ReturnType<typeof vi.fn>
  get: ReturnType<typeof vi.fn>
}

describe('API Client', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  describe('importDeals', () => {
    it('should import deals successfully', async () => {
      const mockDeals: RawDeal[] = [
        {
          tenant: 'Test Tenant',
          address: '123 Main St, City, ST 12345',
          size: '10000',
          rent: '$34/SF',
          lease_type: 'NNN',
          start_date: '2024-01-01',
          term_months: '60',
          source: 'test',
        },
      ]

      const mockResponse = {
        data: {
          imported: 1,
          skipped: 0,
          errors: [],
        },
      }

      mockedAxios.post = vi.fn().mockResolvedValue(mockResponse)

      const client = {
        post: mockedAxios.post,
      }
      vi.spyOn(axios, 'create').mockReturnValue(client as any)

      const result = await importDeals(mockDeals)

      expect(result.imported).toBe(1)
      expect(result.skipped).toBe(0)
      expect(result.errors).toHaveLength(0)
    })

    it('should handle import errors', async () => {
      const mockDeals: RawDeal[] = [
        {
          tenant: '',
          address: '123 Main St',
          size: 'invalid',
          rent: '$34/SF',
          lease_type: 'NNN',
          start_date: '2024-01-01',
          term_months: '60',
          source: 'test',
        },
      ]

      const mockResponse = {
        data: {
          imported: 0,
          skipped: 1,
          errors: [{ index: 0, error: 'Invalid or missing size' }],
        },
      }

      mockedAxios.post = vi.fn().mockResolvedValue(mockResponse)

      const client = {
        post: mockedAxios.post,
      }
      vi.spyOn(axios, 'create').mockReturnValue(client as any)

      const result = await importDeals(mockDeals)

      expect(result.imported).toBe(0)
      expect(result.skipped).toBe(1)
      expect(result.errors).toHaveLength(1)
    })
  })

  describe('getDeals', () => {
    it('should fetch deals with filters', async () => {
      const mockResponse: DealListResponse = {
        deals: [
          {
            id: 1,
            tenant: 'Test Tenant',
            street: '123 Main St',
            city: 'City',
            state: 'ST',
            zip_code: '12345',
            size_sqft: 10000,
            rent_psf: 34.0,
            lease_type: 'NNN',
            lease_start_date: '2024-01-01',
            term_months: 60,
            source: 'test',
            created_at: '2024-01-01T00:00:00Z',
          },
        ],
        total: 1,
        page: 1,
        page_size: 20,
        total_pages: 1,
      }

      mockedAxios.get = vi.fn().mockResolvedValue({ data: mockResponse })

      const client = {
        get: mockedAxios.get,
      }
      vi.spyOn(axios, 'create').mockReturnValue(client as any)

      const result = await getDeals({ city: 'City', page: 1 })

      expect(result.deals).toHaveLength(1)
      expect(result.total).toBe(1)
      expect(result.deals[0].tenant).toBe('Test Tenant')
    })

    it('should handle empty results', async () => {
      const mockResponse: DealListResponse = {
        deals: [],
        total: 0,
        page: 1,
        page_size: 20,
        total_pages: 0,
      }

      mockedAxios.get = vi.fn().mockResolvedValue({ data: mockResponse })

      const client = {
        get: mockedAxios.get,
      }
      vi.spyOn(axios, 'create').mockReturnValue(client as any)

      const result = await getDeals({ city: 'Nonexistent' })

      expect(result.deals).toHaveLength(0)
      expect(result.total).toBe(0)
    })
  })

  describe('getMarketSummary', () => {
    it('should fetch market summary', async () => {
      const mockResponse: MarketSummaryResponse = {
        city: 'Miami',
        state: 'FL',
        deal_count: 5,
        avg_rent_psf: 45.5,
        median_rent_psf: 44.0,
        lease_type_breakdown: [
          { lease_type: 'NNN', count: 3 },
          { lease_type: 'GROSS', count: 2 },
        ],
      }

      mockedAxios.get = vi.fn().mockResolvedValue({ data: mockResponse })

      const client = {
        get: mockedAxios.get,
      }
      vi.spyOn(axios, 'create').mockReturnValue(client as any)

      const result = await getMarketSummary('Miami', 'FL')

      expect(result.city).toBe('Miami')
      expect(result.state).toBe('FL')
      expect(result.deal_count).toBe(5)
      expect(result.avg_rent_psf).toBe(45.5)
      expect(result.lease_type_breakdown).toHaveLength(2)
    })

    it('should handle empty market summary', async () => {
      const mockResponse: MarketSummaryResponse = {
        city: 'Nonexistent',
        state: 'XX',
        deal_count: 0,
        avg_rent_psf: null,
        median_rent_psf: null,
        lease_type_breakdown: [],
      }

      mockedAxios.get = vi.fn().mockResolvedValue({ data: mockResponse })

      const client = {
        get: mockedAxios.get,
      }
      vi.spyOn(axios, 'create').mockReturnValue(client as any)

      const result = await getMarketSummary('Nonexistent', 'XX')

      expect(result.deal_count).toBe(0)
      expect(result.avg_rent_psf).toBeNull()
      expect(result.lease_type_breakdown).toHaveLength(0)
    })
  })
})

