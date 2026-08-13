'use client'

import { useRef, useState, useEffect } from 'react'
import * as FRAGS from '@thatopen/fragments'
import IFCViewer from '../components/IFCViewer'
import { mockClashes, Clash } from '../lib/mockClashes'
import { saveIFCFile, getIFCFile, clearIFCFile } from '@/lib/ifcStorage'
import Link from "next/link";

export default function Home() {
  const fileInputRef = useRef<HTMLInputElement>(null)
  const [fileName, setFileName] = useState<string>('')
  const [ifcFile, setIfcFile] = useState<File | null>(null)
  const [selectedItem, setSelectedItem] = useState<FRAGS.ItemData | null>(null)
  const [categories, setCategories] = useState<string[]>([])
  const [hiddenCategories, setHiddenCategories] = useState<Set<string>>(new Set())
  const [layersOpen, setLayersOpen] = useState(false)
  const [selectedClash, setSelectedClash] = useState<Clash | null>(null)
  const [clashesVisible, setClashesVisible] = useState(false)
  const viewerRef = useRef<{
    resetVisibility: () => void
    toggleCategory: (category: string, visible: boolean) => void
    isolateCategories: (categories: string[]) => void
    addClashMarkers: (clashes: Clash[]) => void
    focusClash: (clash: Clash) => void
    clearModel: () => Promise<void>
  } | null>(null)

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) {
      setFileName(file.name)
      setIfcFile(file)

      await saveIFCFile(file)

      setCategories([])
      setHiddenCategories(new Set())
      setLayersOpen(false)
      setClashesVisible(false)
      setSelectedClash(null)
    }
  }

  useEffect(() => {
    const restoreIFCFile = async () => {
      const savedFile = await getIFCFile()

      if (savedFile) {
        setFileName(savedFile.name)
        setIfcFile(savedFile)
      }
    }

    restoreIFCFile()
  }, [])

  const handleItemClick = (data: FRAGS.ItemData | null) => {
    setSelectedItem(data)
  }

  const handleClearModel = async () => {
    await viewerRef.current?.clearModel()
    await clearIFCFile()

    setIfcFile(null)
    setFileName('')
    setCategories([])
    setHiddenCategories(new Set())
    setLayersOpen(false)
    setClashesVisible(false)
    setSelectedClash(null)
    setSelectedItem(null)

    if (fileInputRef.current) {
      fileInputRef.current.value = ''
    }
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

  const handleIsolateSelected = () => {
    const visible = categories.filter(cat => !hiddenCategories.has(cat))
    viewerRef.current?.isolateCategories(visible)
  }

  const handleToggleClashes = () => {
    if (clashesVisible) {
      viewerRef.current?.addClashMarkers([])
      setClashesVisible(false)
      setSelectedClash(null)
    } else {
      viewerRef.current?.addClashMarkers(mockClashes)
      setClashesVisible(true)
    }
  }

  const handleClashClick = (clash: Clash) => {
    setSelectedClash(clash)
    viewerRef.current?.focusClash(clash)
  }

  const getAttr = (key: string) => {
    if (!selectedItem) return null

    const attr = (selectedItem as Record<string, unknown>)[key]

    if (
      attr &&
      typeof attr === 'object' &&
      'value' in attr
    ) {
      return (attr as { value: unknown }).value
    }

    return null
  }

  const severityColor = (severity: string) => {
    if (severity === 'critical') return '#ff3333'
    if (severity === 'warning') return '#ffaa00'
    return '#33cc66'
  }

  const severityLabel = (severity: string) => {
    if (severity === 'critical') return '🔴 Critical'
    if (severity === 'warning') return '🟡 Warning'
    return '🟢 Resolved'
  }

  return (
    <main style={{ width: '100vw', height: '100vh', position: 'relative' }}>

      {/* left sidebar */}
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

        <Link
          href="/dashboard"
          style={{
            padding: '10px 20px',
            background: '#222',
            color: '#aaa',
            border: '1px solid #333',
            borderRadius: '6px',
            cursor: 'pointer',
            fontFamily: 'sans-serif',
            fontSize: '13px',
            textDecoration: 'none',
            textAlign: 'center'
          }}
        >
          Processing Dashboard
        </Link>

        <Link href="/revisions" style={{
          padding: '10px 20px',
          background: '#222',
          color: '#aaa',
          border: '1px solid #333',
          borderRadius: '6px',
          cursor: 'pointer',
          fontFamily: 'sans-serif',
          fontSize: '13px',
          textDecoration: 'none',
          textAlign: 'center' as const
        }}>
          Revision Comparison
        </Link>

        <button
          onClick={handleClearModel}
          disabled={!ifcFile}
          style={{
            padding: '10px 16px',
            background: 'transparent',
            color: ifcFile ? '#ff5555' : '#555',
            border: '1px solid #333',
            borderRadius: '6px',
            cursor: ifcFile ? 'pointer' : 'not-allowed',
            fontFamily: 'sans-serif',
            fontSize: '13px'
          }}
        >
          Clear Model
        </button>

        {ifcFile && (
          <>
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

            <button
              onClick={handleToggleClashes}
              style={{
                padding: '10px 20px',
                background: clashesVisible ? '#cc4444' : '#444',
                color: 'white',
                border: 'none',
                borderRadius: '6px',
                cursor: 'pointer',
                fontFamily: 'sans-serif'
              }}
            >
              {clashesVisible ? 'Hide Clashes' : 'Show Clashes'}
            </button>
          </>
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
                <button
                  onClick={handleIsolateSelected}
                  style={{
                    marginTop: '6px',
                    padding: '8px',
                    background: '#4a90d9',
                    color: 'white',
                    border: 'none',
                    borderRadius: '4px',
                    cursor: 'pointer',
                    fontFamily: 'sans-serif',
                    fontSize: '12px'
                  }}
                >
                  Isolate Selected
                </button>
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

      {/* clash review panel */}
      {clashesVisible && (
        <div style={{
          position: 'absolute',
          top: '20px',
          right: '20px',
          zIndex: 100,
          background: 'rgba(26, 26, 26, 0.95)',
          border: '1px solid #333',
          borderRadius: '8px',
          width: '300px',
          color: 'white',
          fontFamily: 'sans-serif',
          fontSize: '13px',
          maxHeight: '80vh',
          overflowY: 'auto'
        }}>
          {/* header */}
          <div style={{
            padding: '14px 16px',
            borderBottom: '1px solid #333',
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center'
          }}>
            <h3 style={{ margin: 0, fontSize: '15px' }}>Review Issues</h3>
            <div style={{ display: 'flex', gap: '8px', fontSize: '11px' }}>
              <span style={{ color: '#ff3333' }}>
                🔴 {mockClashes.filter(c => c.severity === 'critical').length}
              </span>
              <span style={{ color: '#ffaa00' }}>
                🟡 {mockClashes.filter(c => c.severity === 'warning').length}
              </span>
              <span style={{ color: '#33cc66' }}>
                🟢 {mockClashes.filter(c => c.severity === 'resolved').length}
              </span>
              <button
                  onClick={handleToggleClashes}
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
          </div>

          {/* clash list */}
          <div style={{ padding: '8px' }}>
            {mockClashes.map(clash => (
              <div
                key={clash.id}
                onClick={() => handleClashClick(clash)}
                style={{
                  padding: '10px 12px',
                  marginBottom: '6px',
                  borderRadius: '6px',
                  cursor: 'pointer',
                  background: selectedClash?.id === clash.id
                    ? 'rgba(74, 144, 217, 0.2)'
                    : 'rgba(255,255,255,0.04)',
                  border: `1px solid ${selectedClash?.id === clash.id
                    ? '#4a90d9'
                    : 'transparent'}`,
                  transition: 'all 0.15s'
                }}
              >
                <div style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  marginBottom: '4px'
                }}>
                  <span style={{ fontWeight: 600 }}>{clash.title}</span>
                  <span style={{
                    fontSize: '11px',
                    color: severityColor(clash.severity)
                  }}>
                    {severityLabel(clash.severity)}
                  </span>
                </div>
                <p style={{ margin: 0, color: '#aaa', fontSize: '12px' }}>
                  {clash.description}
                </p>
              </div>
            ))}
          </div>

          {/* selected clash detail */}
          {selectedClash && (
            <div
              style={{
                padding: '14px 16px',
                borderTop: '1px solid #333',
                background: 'rgba(0,0,0,0.3)',
                display: 'flex',
                flexDirection: 'column',
                gap: '12px'
              }}
            >
              <h4
                style={{
                  margin: 0,
                  fontSize: '14px',
                  color: '#fff'
                }}
              >
                AI Review
              </h4>

              <PropertyRow
                label="Severity"
                value={severityLabel(selectedClash.severity)}
              />

              <PropertyRow
                label="Category"
                value={selectedClash.category}
              />

              <PropertyRow
                label="Code"
                value={selectedClash.code}
              />

              <PropertyRow
                label="Element"
                value={selectedClash.elementRef}
              />

              <div>
                <p
                  style={{
                    margin: '0 0 4px 0',
                    color: '#888',
                    fontSize: '11px',
                    textTransform: 'uppercase'
                  }}
                >
                  Issue Explanation
                </p>

                <p
                  style={{
                    margin: 0,
                    lineHeight: '1.5'
                  }}
                >
                  {selectedClash.description}
                </p>
              </div>

              <div>
                <p
                  style={{
                    margin: '0 0 4px 0',
                    color: '#888',
                    fontSize: '11px',
                    textTransform: 'uppercase'
                  }}
                >
                  Suggested Fix
                </p>

                <p
                  style={{
                    margin: 0,
                    lineHeight: '1.5'
                  }}
                >
                  {selectedClash.suggestedFix}
                </p>
              </div>
            </div>
          )}
        </div>
      )}

      {/* object metadata panel */}
      {selectedItem && !clashesVisible && (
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

function PropertyRow({ label, value }: { label: string; value: unknown }) {
  if (value === null || value === undefined) return null
  return (
    <div style={{ display: 'flex', justifyContent: 'space-between', gap: '8px' }}>
      <span style={{ color: '#888' }}>{label}</span>
      <span style={{ textAlign: 'right' }}>{String(value)}</span>
    </div>
  )
}