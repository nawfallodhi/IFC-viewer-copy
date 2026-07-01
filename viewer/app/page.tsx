'use client'

import { useRef, useState } from 'react'
import * as FRAGS from '@thatopen/fragments'
import IFCViewer from '../components/IFCviewer'

export default function Home() {
  const fileInputRef = useRef<HTMLInputElement>(null)
  const [fileName, setFileName] = useState<string>('')
  const [ifcFile, setIfcFile] = useState<File | null>(null)
  const [selectedItem, setSelectedItem] = useState<FRAGS.ItemData | null>(null)
  const viewerRef = useRef<{ resetVisibility: () => void } | null>(null)

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) {
      setFileName(file.name)
      setIfcFile(file)
    }
  }

  const handleItemClick = (data: FRAGS.ItemData | null) => {
    setSelectedItem(data)
  }

  const handleResetVisibility = () => {
    viewerRef.current?.resetVisibility()
    setSelectedItem(null)
  }

  const getAttr = (key: string) => {
    if (!selectedItem) return null
    const attr = (selectedItem as any)[key]
    if (!attr) return null
    return attr.value !== undefined ? attr.value : null
  }

  return (
    <main style={{ width: '100vw', height: '100vh', position: 'relative' }}>
      {/* toolbar */}
      <div style={{
        position: 'absolute',
        top: '20px',
        right: '20px',
        zIndex: 100,
        display: 'flex',
        flexDirection: 'column',
        gap: '8px'
      }}>
        <button
          onClick={() => fileInputRef.current?.click()}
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
        {ifcFile && (
          <button
            onClick={handleResetVisibility}
            style={{
              padding: '10px 20px',
              background: '#555',
              color: 'white',
              border: 'none',
              borderRadius: '6px',
              cursor: 'pointer',
              fontFamily: 'sans-serif'
            }}
          >
            Reset View
          </button>
        )}
        {fileName && (
          <span style={{ color: 'white', fontSize: '12px' }}>
            Loaded: {fileName}
          </span>
        )}
        <input
          ref={fileInputRef}
          type="file"
          accept=".ifc"
          onChange={handleFileChange}
          style={{ display: 'none' }}
        />
      </div>

      {/* metadata panel */}
      {selectedItem && (
        <div style={{
          position: 'absolute',
          top: '100px',
          right: '20px',
          zIndex: 100,
          background: 'rgba(26, 26, 26, 0.95)',
          border: '1px solid #333',
          borderRadius: '8px',
          padding: '16px',
          width: '280px',
          color: 'white',
          fontFamily: 'sans-serif',
          fontSize: '13px',
          maxHeight: '80vh',
          overflowY: 'auto'
        }}>
          <div style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            marginBottom: '12px'
          }}>
            <h3 style={{ margin: 0, fontSize: '15px' }}>Object Properties</h3>
            <button
              onClick={() => setSelectedItem(null)}
              style={{
                background: 'none',
                border: 'none',
                color: '#888',
                cursor: 'pointer',
                fontSize: '16px'
              }}
            >
              ✕
            </button>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
            <PropertyRow label="Name" value={getAttr('Name')} />
            <PropertyRow label="Type" value={getAttr('Type') || getAttr('ObjectType')} />
            <PropertyRow label="Level" value={getAttr('Level') || getAttr('BuildingStorey')} />
            <PropertyRow label="Material" value={getAttr('Material')} />
            <PropertyRow label="Description" value={getAttr('Description')} />
            <PropertyRow label="Tag" value={getAttr('Tag')} />
            <PropertyRow label="GUID" value={getAttr('GlobalId')} />
          </div>
        </div>
      )}

      <IFCViewer
        ifcFile={ifcFile}
        onItemClick={handleItemClick}
        viewerRef={viewerRef}
      />
    </main>
  )
}

function PropertyRow({ label, value }: { label: string; value: any }) {
  if (value === null || value === undefined) return null
  return (
    <div style={{ display: 'flex', justifyContent: 'space-between', gap: '8px' }}>
      <span style={{ color: '#888' }}>{label}</span>
      <span style={{ textAlign: 'right' }}>{String(value)}</span>
    </div>
  )
}