'use client'

import { useRef, useState } from 'react'
import * as FRAGS from '@thatopen/fragments'
import IFCViewer from '../components/IFCviewer'

export default function Home() {
  const fileInputRef = useRef<HTMLInputElement>(null)
  const [fileName, setFileName] = useState<string>('')
  const [ifcFile, setIfcFile] = useState<File | null>(null)
  const [selectedItem, setSelectedItem] = useState<FRAGS.ItemData | null>(null)
  const [categories, setCategories] = useState<string[]>([])
  const [hiddenCategories, setHiddenCategories] = useState<Set<string>>(new Set())
  const [layersOpen, setLayersOpen] = useState(false)
  const viewerRef = useRef<{
    resetVisibility: () => void
    toggleCategory: (category: string, visible: boolean) => void
    isolateCategories: (categories: string[]) => void
  } | null>(null)

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) {
      setFileName(file.name)
      setIfcFile(file)
      setCategories([])
      setHiddenCategories(new Set())
      setLayersOpen(false)
    }
  }
  
  const handleIsolateSelected = () => {
    const visible = categories.filter(cat => !hiddenCategories.has(cat))
    viewerRef.current?.isolateCategories(visible)
  }

  const handleItemClick = (data: FRAGS.ItemData | null) => {
    setSelectedItem(data)
  }

  const handleResetVisibility = () => {
    viewerRef.current?.resetVisibility()
    setSelectedItem(null)
    setHiddenCategories(new Set())
  }

  const handleToggleCategory = (category: string, checked: boolean) => {
    viewerRef.current?.toggleCategory(category, checked)
    setHiddenCategories(prev => {
      const next = new Set(prev)
      if (checked) next.delete(category)
      else next.add(category)
      return next
    })
  }

  const getAttr = (key: string) => {
    if (!selectedItem) return null
    const attr = (selectedItem as any)[key]
    if (!attr) return null
    return attr.value !== undefined ? attr.value : null
  }

  return (
    <main style={{ width: '100vw', height: '100vh', position: 'relative' }}>

      {/* sidebar */}
      <div style={{
        position: 'absolute',
        top: '20px',
        right: '20px',
        zIndex: 100,
        display: 'flex',
        flexDirection: 'column',
        gap: '8px',
        maxHeight: 'calc(100vh - 40px)',
        overflowY: 'auto'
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
        {ifcFile && categories.length > 0 && (
          <button
            onClick={handleIsolateSelected}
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
            Isolate Selected
          </button>
        )}

        {/* layers dropdown */}
        {categories.length > 0 && (
          <div>
            <button
              onClick={() => setLayersOpen(prev => !prev)}
              style={{
                width: '100%',
                padding: '10px 20px',
                background: '#333',
                color: 'white',
                border: '1px solid #444',
                borderRadius: layersOpen ? '6px 6px 0 0' : '6px',
                cursor: 'pointer',
                fontFamily: 'sans-serif',
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center'
              }}
            >
              <span>Layers</span>
              <span>{layersOpen ? '▲' : '▼'}</span>
            </button>

            {layersOpen && (
              <div style={{
                background: 'rgba(26, 26, 26, 0.97)',
                border: '1px solid #444',
                borderTop: 'none',
                borderRadius: '0 0 6px 6px',
                padding: '10px 14px',
                display: 'flex',
                flexDirection: 'column',
                gap: '6px',
                maxHeight: '300px',
                overflowY: 'auto'
              }}>
                {categories.map(category => (
                  <label
                    key={category}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '8px',
                      cursor: 'pointer',
                      color: hiddenCategories.has(category) ? '#666' : 'white',
                      fontFamily: 'sans-serif',
                      fontSize: '13px'
                    }}
                  >
                    <input
                      type="checkbox"
                      checked={!hiddenCategories.has(category)}
                      onChange={(e) => handleToggleCategory(category, e.target.checked)}
                      style={{ cursor: 'pointer', accentColor: '#4a90d9' }}
                    />
                    {category.replace('IFC', '').replace(/([A-Z])/g, ' $1').trim()}
                  </label>
                ))}
              </div>
            )}
          </div>
        )}

        {fileName && (
          <span style={{ color: '#aaa', fontSize: '12px' }}>
            {fileName}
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
          top: '20px',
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
        onCategoriesLoaded={setCategories}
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