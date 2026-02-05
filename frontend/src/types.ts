export interface RawDeal {
  tenant: string
  address: string
  size?: string
  rent?: string
  lease_type?: string
  start_date?: string
  term_months?: string
  source: string
}

export interface ImportError {
  index: number
  error: string
}

export interface ImportResponse {
  imported: number
  skipped: number
  errors: ImportError[]
}

export interface Deal {
  id: number
  tenant: string
  street: string
  city: string
  state: string
  zip_code: string | null
  size_sqft: number
  rent_psf: number
  lease_type: string
  lease_start_date: string
  term_months: number
  source: string
  created_at: string
}

export interface DealListResponse {
  deals: Deal[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

export interface LeaseTypeBreakdown {
  lease_type: string
  count: number
}

export interface MarketSummaryResponse {
  city: string
  state: string
  deal_count: number
  avg_rent_psf: number | null
  median_rent_psf: number | null
  lease_type_breakdown: LeaseTypeBreakdown[]
}

