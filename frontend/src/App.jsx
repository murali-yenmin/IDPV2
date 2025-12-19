import { useState } from 'react'
import './App.css'

function App() {
  const [file, setFile] = useState(null)
  const [preview, setPreview] = useState(null)
  const [results, setResults] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0]
    if (selectedFile) {
      setFile(selectedFile)
      setPreview(URL.createObjectURL(selectedFile))
      setResults(null)
    }
  }

  const handleUpload = async () => {
    if (!file) return

    setLoading(true)
    setError(null)

    const formData = new FormData()
    formData.append('file', file)

    try {
      const response = await fetch('http://localhost:8000/extract', {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) {
        throw new Error('Extraction failed. Please try again.')
      }

      const data = await response.json()
      setResults(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const exportToCSV = () => {
    if (!results) return;

    let csv = "Description,Qty,Rate,Amount\n";
    results.document.line_items.forEach(item => {
      csv += `"${item.table_description}",${item.table_qty || 0},${item.table_rate || 0},${item.table_amount}\n`;
    });

    const blob = new Blob([csv], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.setAttribute('hidden', '');
    a.setAttribute('href', url);
    a.setAttribute('download', `invoice_${results.document.invoice_number.value}.csv`);
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
  };

  const renderConfidence = (score) => {
    const val = score * 100
    let cls = "conf-high"
    if (val < 50) cls = "conf-low"
    else if (val < 80) cls = "conf-med"

    return <span className={`confidence-chip ${cls}`}>{val.toFixed(0)}%</span>
  }

  return (
    <div className="dashboard-container">
      <header className="glass-card header">
        <h1 className="gradient-text">Intelligence Dashboard <span className="v2">v2.0</span></h1>
        <div className="status-badge">System: <span className="ready">Ready</span></div>
      </header>

      <main className="main-content">
        {/* Left: Upload and Preview */}
        <section className="glass-card left-panel">
          <div className="upload-section">
            <h2 className="section-title">Source Invoice</h2>
            <div className="dropzone">
              <input type="file" onChange={handleFileChange} accept="image/*" id="file-input" />
              <label htmlFor="file-input" className="dropzone-label">
                {file ? file.name : "Click to select or drag & drop"}
              </label>
            </div>
            <button
              className="primary"
              onClick={handleUpload}
              disabled={!file || loading}
            >
              {loading ? "Analyzing..." : "Process Invoice"}
            </button>
          </div>

          {preview && (
            <div className="image-preview-container">
              <img src={preview} alt="Invoice Preview" className="invoice-preview" />
            </div>
          )}
        </section>

        {/* Right: Results */}
        <section className="glass-card right-panel">
          <h2 className="section-title">Extracted Intelligence</h2>

          {error && <div className="error-message">{error}</div>}

          {!results && !loading && (
            <div className="empty-state">
              <p>Upload an invoice to begin extraction.</p>
            </div>
          )}

          {loading && (
            <div className="shimmer-container">
              <div className="shimmer-item"></div>
              <div className="shimmer-item"></div>
              <div className="shimmer-item"></div>
            </div>
          )}

          {results && (
            <div className="intelligence-grid">
              <div className="field-group">
                <div className="field-item">
                  <label>Vendor</label>
                  <div className="value-row">
                    <span className="value">{results.document.vendor.value}</span>
                    {renderConfidence(results.document.vendor.confidence)}
                  </div>
                </div>
                <div className="field-item">
                  <label>Invoice Number</label>
                  <div className="value-row">
                    <span className="value">{results.document.invoice_number.value}</span>
                    {renderConfidence(results.document.invoice_number.confidence)}
                  </div>
                </div>
                <div className="field-item">
                  <label>Date</label>
                  <div className="value-row">
                    <span className="value">{results.document.date.value}</span>
                    {renderConfidence(results.document.date.confidence)}
                  </div>
                </div>
              </div>

              <div className="summary-cards">
                <div className="summary-card">
                  <label>Subtotal</label>
                  <span className="amt">${(results.document.totals.total_amount - results.document.totals.tax_amount).toFixed(2)}</span>
                </div>
                <div className="summary-card highlight">
                  <label>Total Amount</label>
                  <span className="amt">${results.document.totals.total_amount.toFixed(2)}</span>
                </div>
              </div>

              <div className="table-container">
                <div className="table-header">
                  <h3>Line Items</h3>
                  <button className="export-btn" onClick={exportToCSV}>Export CSV</button>
                </div>
                <table className="items-table">
                  <thead>
                    <tr>
                      <th>Description</th>
                      <th>Qty</th>
                      <th>Rate</th>
                      <th>Amount</th>
                    </tr>
                  </thead>
                  <tbody>
                    {results.document.line_items.map((item, idx) => (
                      <tr key={idx}>
                        <td>{item.table_description}</td>
                        <td>{item.table_qty || "-"}</td>
                        <td>{item.table_rate || "-"}</td>
                        <td>{item.table_amount}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              <footer className="intelligence-footer">
                <div className="scoring">
                  Overall System Confidence: {renderConfidence(results.overall_confidence)}
                </div>
                <div className="lang-badge">Detected: {results.document.language.toUpperCase()}</div>
              </footer>
            </div>
          )}
        </section>
      </main>
    </div>
  )
}

export default App
