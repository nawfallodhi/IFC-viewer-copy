'use client'

import { useRef, useState } from 'react'
import IFCViewer from '../components/IFCviewer'

export default function Home() {
  const fileInput = useRef<HTMLInputElement>(null)
  const [fileName,setFileName] = useState<string>('')
  const [ifcFile, setIfcFile] = useState<File | null>(null)

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if(file) {
      setFileName(file.name)
      setIfcFile(file)
    }
  }

  return (
    <main style={{ width: '100vw', height: '100vh', position: 'relative' }}>
      {/* upload button sits on top of viewer */}
      <div style={{
        position: 'absolute',
        top: '20px',
        left: '1100px',
        zIndex: 100,
        display: 'flex',
        flexDirection: 'column',
        gap: '8px'
      }}>
        <button
          onClick={() => fileInput.current?.click()}
          style={{
            padding: '10px 20px',
            background: '#4a90d9',
            color: 'white',
            border: 'none',
            borderRadius: '6px',
            cursor: 'pointer',
            fontFamily: 'sans-serif'
          }}
        >
          Load IFC File
        </button>
        {fileName && (
          <span style={{ color: 'white', fontSize: '12px' }}>
            Loaded: {fileName}
          </span>
        )}
        <input
          ref={fileInput}
          type="file"
          accept=".ifc"
          onChange={handleFileChange}
          style={{ display: 'none' }}
        />
      </div>

      <IFCViewer ifcFile={ifcFile} />
    </main>
  )
}