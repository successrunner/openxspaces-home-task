import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom'
import ImportPage from './pages/ImportPage'
import ExplorerPage from './pages/ExplorerPage'
import MarketSummaryPage from './pages/MarketSummaryPage'
import './App.css'

function App() {
  return (
    <Router>
      <div className="app">
        <nav className="navbar">
          <div className="nav-container">
            <h1 className="nav-title">Deal Explorer</h1>
            <div className="nav-links">
              <Link to="/" className="nav-link">Import</Link>
              <Link to="/explorer" className="nav-link">Explorer</Link>
              <Link to="/market-summary" className="nav-link">Market Summary</Link>
            </div>
          </div>
        </nav>
        <main className="main-content">
          <Routes>
            <Route path="/" element={<ImportPage />} />
            <Route path="/explorer" element={<ExplorerPage />} />
            <Route path="/market-summary" element={<MarketSummaryPage />} />
          </Routes>
        </main>
      </div>
    </Router>
  )
}

export default App

