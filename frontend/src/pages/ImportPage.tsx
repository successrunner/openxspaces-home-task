import { useState } from 'react'
import { importDeals } from '../api/deals'
import { RawDeal, ImportResponse } from '../types'
import './ImportPage.css'

function ImportPage() {
  const [jsonInput, setJsonInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<ImportResponse | null>(null)
  const [error, setError] = useState<string | null>(null)

  const handleImport = async () => {
    if (!jsonInput.trim()) {
      setError('Please enter JSON data')
      return
    }

    setLoading(true)
    setError(null)
    setResult(null)

    try {
      const deals: RawDeal[] = JSON.parse(jsonInput)
      if (!Array.isArray(deals)) {
        throw new Error('JSON must be an array of deals')
      }

      const response = await importDeals(deals)
      setResult(response)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to import deals')
    } finally {
      setLoading(false)
    }
  }

  const handleFileUpload = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0]
    if (!file) return

    const reader = new FileReader()
    reader.onload = (e) => {
      const text = e.target?.result as string
      setJsonInput(text)
    }
    reader.readAsText(file)
  }

  return (
    <div className="import-page">
      <h2>Import Deals</h2>
      <p className="page-description">
        Paste or upload raw JSON deal data to import into the system.
      </p>

      <div className="import-section">
        <div className="input-group">
          <label htmlFor="file-upload" className="file-upload-label">
            Upload JSON File
          </label>
          <input
            id="file-upload"
            type="file"
            accept=".json"
            onChange={handleFileUpload}
            className="file-input"
          />
        </div>

        <div className="textarea-group">
          <label htmlFor="json-input">Or Paste JSON Data:</label>
          <textarea
            id="json-input"
            value={jsonInput}
            onChange={(e) => setJsonInput(e.target.value)}
            placeholder='[{"tenant": "Acme Corp", "address": "123 Main St, City, ST 12345", ...}]'
            className="json-textarea"
            rows={15}
          />
        </div>

        <button
          onClick={handleImport}
          disabled={loading || !jsonInput.trim()}
          className="import-button"
        >
          {loading ? 'Importing...' : 'Import Deals'}
        </button>
      </div>

      {error && (
        <div className="error-message">
          <strong>Error:</strong> {error}
        </div>
      )}

      {result && (
        <div className="result-section">
          <h3>Import Results</h3>
          <div className="result-stats">
            <div className="stat-card success">
              <div className="stat-value">{result.imported}</div>
              <div className="stat-label">Imported</div>
            </div>
            <div className="stat-card warning">
              <div className="stat-value">{result.skipped}</div>
              <div className="stat-label">Skipped</div>
            </div>
          </div>

          {result.errors.length > 0 && (
            <div className="errors-section">
              <h4>Errors ({result.errors.length}):</h4>
              <div className="errors-list">
                {result.errors.map((err, idx) => (
                  <div key={idx} className="error-item">
                    <span className="error-index">Row {err.index}:</span>
                    <span className="error-text">{err.error}</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export default ImportPage

