import { useState } from 'react'
import { scanRepository } from './utils/api'
import Header from './components/Header'
import ScanInput from './components/ScanInput'
import ScanProgress from './components/ScanProgress'
import Dashboard from './components/Dashboard'

export default function App() {
  const [scanState, setScanState] = useState('idle')
  const [scanResults, setScanResults] = useState(null)
  const [error, setError] = useState(null)
  const [currentUrl, setCurrentUrl] = useState('')

  const handleScan = async (url) => {
    setCurrentUrl(url)
    setScanState('scanning')
    setError(null)
    try {
      const results = await scanRepository(url)
      setScanResults(results)
      setScanState('results')
    } catch (e) {
      setError(e.message || 'Failed to scan repository. Please check the URL and try again.')
      setScanState('error')
    }
  }

  const handleNewScan = () => {
    setScanState('idle')
    setScanResults(null)
    setError(null)
    setCurrentUrl('')
  }

  return (
    <div className="app">
      <Header showNewScan={scanState === 'results'} onNewScan={handleNewScan} />
      {(scanState === 'idle' || scanState === 'error') && (
        <ScanInput onScan={handleScan} error={error} />
      )}
      {scanState === 'scanning' && <ScanProgress repoUrl={currentUrl} />}
      {scanState === 'results' && scanResults && <Dashboard results={scanResults} />}
    </div>
  )
}
