import { useState, useEffect } from 'react'
import { getDeals } from '../api/deals'
import { Deal, DealListResponse } from '../types'
import './ExplorerPage.css'

function ExplorerPage() {
  const [deals, setDeals] = useState<Deal[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [pageSize] = useState(20)
  const [totalPages, setTotalPages] = useState(0)

  // Filters
  const [city, setCity] = useState('')
  const [state, setState] = useState('')
  const [minSqft, setMinSqft] = useState('')
  const [maxSqft, setMaxSqft] = useState('')
  const [minRent, setMinRent] = useState('')
  const [maxRent, setMaxRent] = useState('')
  const [leaseType, setLeaseType] = useState('')
  const [search, setSearch] = useState('')
  const [sortBy, setSortBy] = useState('created_at')
  const [sortOrder, setSortOrder] = useState('desc')

  const fetchDeals = async () => {
    setLoading(true)
    setError(null)

    try {
      const params: any = {
        page,
        page_size: pageSize,
        sort_by: sortBy,
        sort_order: sortOrder,
      }

      if (city) params.city = city
      if (state) params.state = state
      if (minSqft) params.min_sqft = parseInt(minSqft)
      if (maxSqft) params.max_sqft = parseInt(maxSqft)
      if (minRent) params.min_rent_psf = parseFloat(minRent)
      if (maxRent) params.max_rent_psf = parseFloat(maxRent)
      if (leaseType) params.lease_type = leaseType
      if (search) params.search = search

      const response: DealListResponse = await getDeals(params)
      setDeals(response.deals)
      setTotal(response.total)
      setTotalPages(response.total_pages)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch deals')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchDeals()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [page, sortBy, sortOrder])

  const handleFilter = () => {
    setPage(1)
    fetchDeals()
  }

  const handleSort = (newSortBy: string) => {
    if (sortBy === newSortBy) {
      setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc')
    } else {
      setSortBy(newSortBy)
      setSortOrder('desc')
    }
  }

  const formatCurrency = (value: number) => {
    return `$${value.toFixed(2)}`
  }

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString()
  }

  return (
    <div className="explorer-page">
      <h2>Deals Explorer</h2>

      <div className="filters-section">
        <div className="filters-grid">
          <div className="filter-group">
            <label>City</label>
            <input
              type="text"
              value={city}
              onChange={(e) => setCity(e.target.value)}
              placeholder="Filter by city"
            />
          </div>

          <div className="filter-group">
            <label>State</label>
            <input
              type="text"
              value={state}
              onChange={(e) => setState(e.target.value)}
              placeholder="Filter by state"
            />
          </div>

          <div className="filter-group">
            <label>Min Sqft</label>
            <input
              type="number"
              value={minSqft}
              onChange={(e) => setMinSqft(e.target.value)}
              placeholder="Min size"
            />
          </div>

          <div className="filter-group">
            <label>Max Sqft</label>
            <input
              type="number"
              value={maxSqft}
              onChange={(e) => setMaxSqft(e.target.value)}
              placeholder="Max size"
            />
          </div>

          <div className="filter-group">
            <label>Min Rent ($/SF)</label>
            <input
              type="number"
              value={minRent}
              onChange={(e) => setMinRent(e.target.value)}
              placeholder="Min rent"
            />
          </div>

          <div className="filter-group">
            <label>Max Rent ($/SF)</label>
            <input
              type="number"
              value={maxRent}
              onChange={(e) => setMaxRent(e.target.value)}
              placeholder="Max rent"
            />
          </div>

          <div className="filter-group">
            <label>Lease Type</label>
            <select
              value={leaseType}
              onChange={(e) => setLeaseType(e.target.value)}
            >
              <option value="">All</option>
              <option value="NNN">NNN</option>
              <option value="GROSS">GROSS</option>
              <option value="MODIFIED">MODIFIED</option>
              <option value="UNKNOWN">UNKNOWN</option>
            </select>
          </div>

          <div className="filter-group">
            <label>Search</label>
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search tenant or address"
            />
          </div>
        </div>

        <button onClick={handleFilter} className="filter-button">
          Apply Filters
        </button>
      </div>

      {error && (
        <div className="error-message">
          <strong>Error:</strong> {error}
        </div>
      )}

      <div className="table-section">
        {loading ? (
          <div className="loading">Loading deals...</div>
        ) : (
          <>
            <div className="table-header">
              <p className="results-count">
                Showing {deals.length} of {total} deals
              </p>
            </div>

            <div className="table-container">
              <table className="deals-table">
                <thead>
                  <tr>
                    <th onClick={() => handleSort('created_at')} className="sortable">
                      Tenant {sortBy === 'created_at' && (sortOrder === 'asc' ? '↑' : '↓')}
                    </th>
                    <th>Address</th>
                    <th>City/State</th>
                    <th onClick={() => handleSort('size')} className="sortable">
                      Size (sqft) {sortBy === 'size' && (sortOrder === 'asc' ? '↑' : '↓')}
                    </th>
                    <th onClick={() => handleSort('rent')} className="sortable">
                      Rent ($/SF) {sortBy === 'rent' && (sortOrder === 'asc' ? '↑' : '↓')}
                    </th>
                    <th>Lease Type</th>
                    <th>Start Date</th>
                    <th>Term (mo)</th>
                    <th>Source</th>
                  </tr>
                </thead>
                <tbody>
                  {deals.length === 0 ? (
                    <tr>
                      <td colSpan={9} className="no-data">
                        No deals found
                      </td>
                    </tr>
                  ) : (
                    deals.map((deal) => (
                      <tr key={deal.id}>
                        <td>{deal.tenant}</td>
                        <td>{deal.street}</td>
                        <td>
                          {deal.city}, {deal.state}
                        </td>
                        <td>{deal.size_sqft.toLocaleString()}</td>
                        <td>{formatCurrency(deal.rent_psf)}</td>
                        <td>{deal.lease_type}</td>
                        <td>{formatDate(deal.lease_start_date)}</td>
                        <td>{deal.term_months}</td>
                        <td>{deal.source}</td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>

            {totalPages > 1 && (
              <div className="pagination">
                <button
                  onClick={() => setPage(page - 1)}
                  disabled={page === 1}
                  className="page-button"
                >
                  Previous
                </button>
                <span className="page-info">
                  Page {page} of {totalPages}
                </span>
                <button
                  onClick={() => setPage(page + 1)}
                  disabled={page === totalPages}
                  className="page-button"
                >
                  Next
                </button>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  )
}

export default ExplorerPage

