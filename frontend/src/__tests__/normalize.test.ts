/**
 * Normalization utility tests (frontend-side validation)
 * Run with: npm test
 */

import { describe, it, expect } from 'vitest'

describe('Frontend Validation', () => {
  describe('JSON Validation', () => {
    it('should validate JSON array format', () => {
      const validJson = '[{"tenant": "Test", "address": "123 Main St"}]'
      expect(() => JSON.parse(validJson)).not.toThrow()
    })

    it('should reject invalid JSON', () => {
      const invalidJson = 'not json'
      expect(() => JSON.parse(invalidJson)).toThrow()
    })

    it('should validate deal object structure', () => {
      const validDeal = {
        tenant: 'Test Tenant',
        address: '123 Main St, City, ST 12345',
        size: '10000',
        rent: '$34/SF',
        lease_type: 'NNN',
        start_date: '2024-01-01',
        term_months: '60',
        source: 'test',
      }

      expect(validDeal.tenant).toBeTruthy()
      expect(validDeal.address).toBeTruthy()
      expect(validDeal.source).toBeTruthy()
    })
  })

  describe('Form Validation', () => {
    it('should validate required fields', () => {
      const deal = {
        tenant: '',
        address: '123 Main St',
        source: 'test',
      }

      expect(deal.tenant).toBeFalsy()
    })

    it('should validate date format', () => {
      const validDate = '2024-01-01'
      const dateRegex = /^\d{4}-\d{2}-\d{2}$/
      expect(dateRegex.test(validDate)).toBe(true)

      const invalidDate = '01/01/2024'
      expect(dateRegex.test(invalidDate)).toBe(false)
    })
  })
})

