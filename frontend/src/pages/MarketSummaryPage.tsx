import { useState } from 'react'
import { getMarketSummary } from '../api/deals'
import { MarketSummaryResponse } from '../types'
import './MarketSummaryPage.css'

function MarketSummaryPage() {
  const [city, setCity] = useState('')
  const [state, setState] = useState('')
  const [minSqft, setMinSqft] = useState('')
  const [maxSqft, setMaxSqft] = useState('')
  const [loading, setLoading] = useState(false)
  const [summary, setSummary] = useState<MarketSummaryResponse | null>(null)
  const [error, setError] = useState<string | null>(null)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()

    if (!city || !state) {
      setError('Please enter both city and state')
      return
    }

    setLoading(true)
    setError(null)

    try {
      const min = minSqft ? parseInt(minSqft) : undefined
      const max = maxSqft ? parseInt(maxSqft) : undefined
      const response = await getMarketSummary(city, state, min, max)
      setSummary(response)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch market summary')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="market-summary-page">
      <h2>Market Summary</h2>
      <p className="page-description">
        Get market statistics for deals in a specific city and state.
      </p>

      <form onSubmit={handleSubmit} className="summary-form">
        <div className="form-grid">
          <div className="form-group">
            <label htmlFor="city">City *</label>
            <input
              id="city"
              type="text"
              value={city}
              onChange={(e) => setCity(e.target.value)}
              placeholder="e.g., Miami"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="state">State *</label>
            <input
              id="state"
              type="text"
              value={state}
              onChange={(e) => setState(e.target.value)}
              placeholder="e.g., FL"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="min-sqft">Min Sqft (optional)</label>
            <input
              id="min-sqft"
              type="number"
              value={minSqft}
              onChange={(e) => setMinSqft(e.target.value)}
              placeholder="Minimum size"
            />
          </div>

          <div className="form-group">
            <label htmlFor="max-sqft">Max Sqft (optional)</label>
            <input
              id="max-sqft"
              type="number"
              value={maxSqft}
              onChange={(e) => setMaxSqft(e.target.value)}
              placeholder="Maximum size"
            />
          </div>
        </div>

        <button type="submit" disabled={loading} className="submit-button">
          {loading ? 'Loading...' : 'Get Summary'}
        </button>
      </form>

      {error && (
        <div className="error-message">
          <strong>Error:</strong> {error}
        </div>
      )}

      {summary && (
        <div className="summary-results">
          <h3>
            Market Summary: {summary.city}, {summary.state}
          </h3>

          <div className="stats-grid">
            <div className="stat-card">
              <div className="stat-label">Total Deals</div>
              <div className="stat-value">{summary.deal_count}</div>
            </div>

            <div className="stat-card">
              <div className="stat-label">Average Rent ($/SF)</div>
              <div className="stat-value">
                {summary.avg_rent_psf
                  ? `$${summary.avg_rent_psf.toFixed(2)}`
                  : 'N/A'}
              </div>
            </div>

            <div className="stat-card">
              <div className="stat-label">Median Rent ($/SF)</div>
              <div className="stat-value">
                {summary.median_rent_psf
                  ? `$${summary.median_rent_psf.toFixed(2)}`
                  : 'N/A'}
              </div>
            </div>
          </div>

          {summary.lease_type_breakdown.length > 0 && (
            <div className="breakdown-section">
              <h4>Lease Type Breakdown</h4>
              <div className="breakdown-list">
                {summary.lease_type_breakdown.map((item, idx) => (
                  <div key={idx} className="breakdown-item">
                    <span className="breakdown-type">{item.lease_type}</span>
                    <span className="breakdown-count">{item.count} deals</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {summary.deal_count === 0 && (
            <div className="no-data-message">
              No deals found for {summary.city}, {summary.state}
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export default MarketSummaryPage

