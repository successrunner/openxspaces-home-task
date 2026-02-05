import client from './client'
import { RawDeal, ImportResponse, DealListResponse, MarketSummaryResponse } from '../types'

export const importDeals = async (deals: RawDeal[]): Promise<ImportResponse> => {
  const response = await client.post<ImportResponse>('/deals/import', deals)
  return response.data
}

export const getDeals = async (params: {
  city?: string
  state?: string
  min_sqft?: number
  max_sqft?: number
  min_rent_psf?: number
  max_rent_psf?: number
  lease_type?: string
  search?: string
  page?: number
  page_size?: number
  sort_by?: string
  sort_order?: string
}): Promise<DealListResponse> => {
  const response = await client.get<DealListResponse>('/deals', { params })
  return response.data
}

export const getMarketSummary = async (
  city: string,
  state: string,
  min_sqft?: number,
  max_sqft?: number
): Promise<MarketSummaryResponse> => {
  const response = await client.get<MarketSummaryResponse>('/analytics/market-summary', {
    params: { city, state, min_sqft, max_sqft },
  })
  return response.data
}

