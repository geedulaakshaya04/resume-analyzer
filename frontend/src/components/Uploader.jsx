import { useState, useRef } from 'react'

/**
 * Uploader.jsx
 * PDF drag-and-drop + click-to-browse upload zone.
 */
export default function Uploader({ file, setFile }) {
  const [dragging, setDragging] = useState(false)
  const inputRef = useRef(null)

  const handleFile = (f) => {
    if (f && f.type === 'application/pdf') {
      setFile(f)
    } else if (f) {
      alert('Please upload a PDF file.')
    }
  }

  const onDrop = (e) => {
    e.preventDefault()
    setDragging(false)
    handleFile(e.dataTransfer.files[0])
  }

  const formatSize = (bytes) => {
    if (bytes < 1024) return `${bytes} B`
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
    return `${(bytes / 1024 / 1024).toFixed(1)} MB`
  }

  return (
    <div>
      <div
        className={`upload-zone ${dragging ? 'drag-over' : ''} ${file ? 'has-file' : ''}`}
        onClick={() => !file && inputRef.current.click()}
        onDragOver={(e) => { e.preventDefault(); setDragging(true) }}
        onDragLeave={() => setDragging(false)}
        onDrop={onDrop}
      >
        <div className="upload-icon">
          {file ? '✅' : '📄'}
        </div>
        {file ? (
          <h3 style={{ color: 'var(--green)' }}>Resume Ready!</h3>
        ) : (
          <>
            <h3>Drop your PDF resume here</h3>
            <p>or click to browse files</p>
          </>
        )}
        <input
          ref={inputRef}
          type="file"
          accept="application/pdf"
          style={{ display: 'none' }}
          id="resume-file-input"
          onChange={(e) => handleFile(e.target.files[0])}
        />
      </div>

      {file && (
        <div className="file-info">
          <span>📎</span>
          <span style={{ flex: 1, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
            {file.name}
          </span>
          <span style={{ opacity: 0.7 }}>{formatSize(file.size)}</span>
          <button
            onClick={(e) => { e.stopPropagation(); setFile(null) }}
            style={{ background: 'none', border: 'none', cursor: 'pointer', color: 'var(--red)', fontSize: '16px', padding: 0 }}
            title="Remove file"
          >✕</button>
        </div>
      )}
    </div>
  )
}
