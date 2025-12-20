import { useState } from 'react'
import './App.css'

function App() {
  const [file, setFile] = useState(null)
  const [preview, setPreview] = useState(null)
  const [results, setResults] = useState(null)
  const [editableData, setEditableData] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [isSaved, setIsSaved] = useState(false)

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0]
    if (selectedFile) {
      setFile(selectedFile)
      setPreview(URL.createObjectURL(selectedFile))
      setResults(null)
      setEditableData(null)
      setIsSaved(false)
    }
  }

  const handleUpload = async () => {
    if (!file) return

    setLoading(true)
    setError(null)
    setIsSaved(false)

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
      setEditableData(data.data) // Initialize editable state
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleFieldChange = (field, value) => {
    setEditableData(prev => ({ ...prev, [field]: value }))
    setIsSaved(false)
  }

  const handleTableChange = (idx, col, value) => {
    const newItems = [...editableData.line_items]
    newItems[idx] = { ...newItems[idx], [col]: value }
    setEditableData(prev => ({ ...prev, line_items: newItems }))
    setIsSaved(false)
  }

  const exportToExcel = async () => {
    if (!editableData) return;

    try {
      const response = await fetch('http://localhost:8000/export', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          invoice: {
            vendor: editableData.vendor,
            invoice_no: editableData.invoice_no,
            date: editableData.date,
            total_amount: editableData.total_amount
          },
          line_items: editableData.line_items
        }),
      });

      if (!response.ok) throw new Error('Export failed');

      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `invoice_${editableData.invoice_no || 'export'}.xlsx`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
    } catch (err) {
      alert("Failed to export Excel: " + err.message);
    }
  };

  const renderConfidence = (score) => {
    const val = (score || 0.9) * 100
    let cls = "conf-high"
    if (val < 50) cls = "conf-low"
    else if (val < 80) cls = "conf-med"

    return <span className={`confidence-chip ${cls}`}>{val.toFixed(0)}%</span>
  }

  return (
    <div className="dashboard-container">
      <header className="glass-card header">
        <h1 className="gradient-text">Intelligence Dashboard <span className="v2">v2.1</span></h1>
        <div className="header-status">
          <div className="status-badge">System: <span className="ready">Active</span></div>
          {isSaved && <div className="save-indicator">✓ Data Validated</div>}
        </div>
      </header>

      <main className="main-content">
        <section className="glass-card left-panel">
          <div className="upload-section">
            <h2 className="section-title">Source Invoice</h2>
            <div className="dropzone">
              <input type="file" onChange={handleFileChange} accept="image/*,application/pdf" id="file-input" />
              <label htmlFor="file-input" className="dropzone-label">
                {file ? <span className="file-active">{file.name}</span> : "Click to select or drag & drop"}
              </label>
            </div>
            <button
              className="primary full-width"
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

        <section className="glass-card right-panel">
          <div className="panel-header">
            <h2 className="section-title">Extracted Intelligence</h2>
            {editableData && (
              <button className="save-btn" onClick={() => setIsSaved(true)}>
                {isSaved ? "Saved" : "Save Changes"}
              </button>
            )}
          </div>

          {error && <div className="error-message">{error}</div>}

          {!results && !loading && (
            <div className="empty-state">
              <div className="empty-icon">📂</div>
              <p>Upload an invoice to begin extraction.</p>
            </div>
          )}

          {loading && (
            <div className="shimmer-container">
              <div className="shimmer-item title"></div>
              <div className="shimmer-grid">
                <div className="shimmer-item"></div>
                <div className="shimmer-item"></div>
                <div className="shimmer-item"></div>
              </div>
              <div className="shimmer-item table"></div>
            </div>
          )}

          {editableData && (
            <div className="intelligence-grid">
              <div className="field-group">
                <div className="field-item">
                  <label>Vendor {renderConfidence(results.confidence?.vendor_name)}</label>
                  <input
                    type="text"
                    value={editableData.vendor || ""}
                    onChange={(e) => handleFieldChange('vendor', e.target.value)}
                    className="editable-input"
                  />
                </div>
                <div className="field-item">
                  <label>Invoice Number {renderConfidence(results.confidence?.invoice_no)}</label>
                  <input
                    type="text"
                    value={editableData.invoice_no || ""}
                    onChange={(e) => handleFieldChange('invoice_no', e.target.value)}
                    className="editable-input"
                  />
                </div>
                <div className="field-item">
                  <label>Date {renderConfidence(results.confidence?.invoice_date)}</label>
                  <input
                    type="text"
                    value={editableData.date || ""}
                    onChange={(e) => handleFieldChange('date', e.target.value)}
                    className="editable-input"
                  />
                </div>
              </div>

              <div className="summary-cards">
                <div className="summary-card highlight">
                  <div className="card-header">
                    <label>Total Amount</label>
                    {renderConfidence(results.confidence?.total_amount)}
                  </div>
                  <div className="amt-container">
                    <span className="currency">$</span>
                    <input
                      type="text"
                      value={editableData.total_amount || "0.00"}
                      onChange={(e) => handleFieldChange('total_amount', e.target.value)}
                      className="amt-input"
                    />
                  </div>
                </div>
              </div>

              {editableData.line_items && editableData.line_items.length > 0 && (
                <div className="table-container">
                  <div className="table-header">
                    <h3>Itemized Breakdown</h3>
                    <button className="export-btn-premium" onClick={exportToExcel}>
                      <span className="icon">⬇</span> Export Excel
                    </button>
                  </div>
                  <div className="table-wrapper">
                    <table className="items-table">
                      <thead>
                        <tr>
                          <th>Description</th>
                          <th className="w-15">Qty</th>
                          <th className="w-20">Price</th>
                          <th className="w-20">Amount</th>
                        </tr>
                      </thead>
                      <tbody>
                        {editableData.line_items.map((item, idx) => (
                          <tr key={idx}>
                            <td>
                              <input
                                type="text"
                                value={item.description}
                                onChange={(e) => handleTableChange(idx, 'description', e.target.value)}
                                className="cell-input"
                              />
                            </td>
                            <td>
                              <input
                                type="text"
                                value={item.qty}
                                onChange={(e) => handleTableChange(idx, 'qty', e.target.value)}
                                className="cell-input text-center"
                              />
                            </td>
                            <td>
                              <input
                                type="text"
                                value={item.unit_price}
                                onChange={(e) => handleTableChange(idx, 'unit_price', e.target.value)}
                                className="cell-input text-right"
                              />
                            </td>
                            <td>
                              <input
                                type="text"
                                value={item.amount}
                                onChange={(e) => handleTableChange(idx, 'amount', e.target.value)}
                                className="cell-input text-right bold"
                              />
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              )}

              <footer className="intelligence-footer">
                <div className="scoring-meta">
                  Status: <strong>Ready for Verification</strong>
                </div>
              </footer>
            </div>
          )}
        </section>
      </main>
    </div>
  )
}

export default App
