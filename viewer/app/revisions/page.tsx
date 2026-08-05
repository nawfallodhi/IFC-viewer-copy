'use client'

import { useState } from 'react'
import { diffSnapshots, SnapshotDiff } from '@/utils/diffSnapshots'
import { BIMSnapshot } from '@/types/snapshot'
import snapshotV1 from '@/mock/snapshot_v1.json'
import snapshotV2 from '@/mock/snapshot_v2.json'
import Link from 'next/link'

export default function RevisionsPage() {
  const [diff, setDiff] = useState<SnapshotDiff | null>(null)
  const [compared, setCompared] = useState(false)

  const handleCompare = () => {
    const result = diffSnapshots(
      snapshotV1 as BIMSnapshot,
      snapshotV2 as BIMSnapshot
    )
    setDiff(result)
    setCompared(true)
  }

  const handleReset = () => {
    setDiff(null)
    setCompared(false)
  }

  return (
    <main style={{
      minHeight: '100vh',
      background: '#111',
      color: 'white',
      fontFamily: 'sans-serif',
      padding: '24px'
    }}>
      {/* header */}
      <div style={{
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        marginBottom: '24px'
      }}>
        <div>
          <h1 style={{ margin: 0, fontSize: '22px' }}>Revision Comparison</h1>
          <p style={{ margin: '4px 0 0 0', color: '#666', fontSize: '13px' }}>
            BIM Snapshot Diff — Revision {snapshotV1.revision} → Revision {snapshotV2.revision}
          </p>
        </div>
        <div style={{ display: 'flex', gap: '8px' }}>
          {compared && (
            <button
              onClick={handleReset}
              style={buttonStyle('#333')}
            >
              Reset
            </button>
          )}
          <button
            onClick={handleCompare}
            style={buttonStyle('#4a90d9')}
          >
            Compare Snapshots
          </button>
        </div>
      </div>

      {/* snapshot info */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: '1fr 1fr',
        gap: '16px',
        marginBottom: '24px'
      }}>
        <SnapshotCard
          label="Previous Snapshot"
          snapshot={snapshotV1 as BIMSnapshot}
        />
        <SnapshotCard
          label="Current Snapshot"
          snapshot={snapshotV2 as BIMSnapshot}
        />
      </div>

      {/* diff results */}
      {compared && diff && (
        <>
          {/* summary */}
          <div style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(3, 1fr)',
            gap: '16px',
            marginBottom: '24px'
          }}>
            <SummaryCard
              label="Added"
              count={diff.added.length}
              color="#33cc66"
            />
            <SummaryCard
              label="Modified"
              count={diff.modified.length}
              color="#ffaa00"
            />
            <SummaryCard
              label="Removed"
              count={diff.removed.length}
              color="#ff3333"
            />
          </div>

          {/* added elements */}
          {diff.added.length > 0 && (
            <Section title="Added" color="#33cc66">
              {diff.added.map(el => (
                <ElementCard
                  key={el.guid}
                  element={el}
                  color="#33cc66"
                  tag="ADDED"
                />
              ))}
            </Section>
          )}

          {/* modified elements */}
          {diff.modified.length > 0 && (
            <Section title="Modified" color="#ffaa00">
              {diff.modified.map(({ old, new: newEl }) => (
                <div
                  key={old.guid}
                  style={{
                    ...cardStyle,
                    borderLeft: '3px solid #ffaa00',
                    marginBottom: '12px'
                  }}
                >
                  <div style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    marginBottom: '12px'
                  }}>
                    <div>
                      <span style={{
                        fontSize: '11px',
                        color: '#ffaa00',
                        background: 'rgba(255,170,0,0.1)',
                        padding: '2px 8px',
                        borderRadius: '4px',
                        marginRight: '8px'
                      }}>
                        MODIFIED
                      </span>
                      <span style={{ fontWeight: 600 }}>{old.name}</span>
                    </div>
                    <span style={{ color: '#555', fontSize: '12px' }}>
                      {old.type} · {old.level}
                    </span>
                  </div>

                  {/* property diff */}
                  <div style={{
                    display: 'grid',
                    gridTemplateColumns: '1fr 1fr',
                    gap: '12px'
                  }}>
                    <div>
                      <p style={{ margin: '0 0 6px 0', color: '#666', fontSize: '11px', textTransform: 'uppercase' }}>
                        Before
                      </p>
                      {Object.entries(old.properties).map(([key, val]) => (
                        <div key={key} style={{
                          display: 'flex',
                          justifyContent: 'space-between',
                          fontSize: '13px',
                          padding: '3px 0',
                          color: (newEl.properties[key] !== val) ? '#ff6666' : '#aaa'
                        }}>
                          <span>{key}</span>
                          <span>{String(val)}</span>
                        </div>
                      ))}
                    </div>
                    <div>
                      <p style={{ margin: '0 0 6px 0', color: '#666', fontSize: '11px', textTransform: 'uppercase' }}>
                        After
                      </p>
                      {Object.entries(newEl.properties).map(([key, val]) => (
                        <div key={key} style={{
                          display: 'flex',
                          justifyContent: 'space-between',
                          fontSize: '13px',
                          padding: '3px 0',
                          color: (old.properties[key] !== val) ? '#66ff99' : '#aaa'
                        }}>
                          <span>{key}</span>
                          <span>{String(val)}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              ))}
            </Section>
          )}

          {/* removed elements */}
          {diff.removed.length > 0 && (
            <Section title="Removed" color="#ff3333">
              {diff.removed.map(el => (
                <ElementCard
                  key={el.guid}
                  element={el}
                  color="#ff3333"
                  tag="REMOVED"
                />
              ))}
            </Section>
          )}

          {/* no changes */}
          {diff.added.length === 0 && diff.modified.length === 0 && diff.removed.length === 0 && (
            <div style={{ ...cardStyle, textAlign: 'center', padding: '40px' }}>
              <p style={{ color: '#555', margin: 0 }}>No changes detected between snapshots.</p>
            </div>
          )}
        </>
      )}

      {/* nav links */}
      <div style={{ marginTop: '24px', display: 'flex', gap: '16px' }}>
        <Link href="/" style={linkStyle}>← Back to Viewer</Link>
        <Link href="/dashboard" style={linkStyle}>Processing Dashboard</Link>
      </div>
    </main>
  )
}

function SnapshotCard({ label, snapshot }: { label: string; snapshot: BIMSnapshot }) {
  return (
    <div style={cardStyle}>
      <p style={{ margin: '0 0 10px 0', color: '#555', fontSize: '11px', textTransform: 'uppercase' }}>
        {label}
      </p>
      <div style={{ display: 'flex', flexDirection: 'column', gap: '6px', fontSize: '13px' }}>
        <Row label="Project" value={snapshot.projectId} />
        <Row label="Revision" value={`v${snapshot.revision}`} />
        <Row label="Date" value={snapshot.createdAt} />
        <Row label="Elements" value={String(snapshot.elements.length)} />
      </div>
    </div>
  )
}

function SummaryCard({ label, count, color }: { label: string; count: number; color: string }) {
  return (
    <div style={{ ...cardStyle, textAlign: 'center' }}>
      <div style={{ fontSize: '36px', fontWeight: 700, color }}>{count}</div>
      <div style={{ fontSize: '12px', color: '#666', marginTop: '4px' }}>{label}</div>
    </div>
  )
}

function Section({ title, color, children }: { title: string; color: string; children: React.ReactNode }) {
  return (
    <div style={{ marginBottom: '24px' }}>
      <h3 style={{
        margin: '0 0 12px 0',
        fontSize: '13px',
        color,
        textTransform: 'uppercase',
        letterSpacing: '0.05em'
      }}>
        {title}
      </h3>
      {children}
    </div>
  )
}

function ElementCard({ element, color, tag }: {
  element: ReturnType<typeof Object.assign>
  color: string
  tag: string
}) {
  return (
    <div style={{
      ...cardStyle,
      borderLeft: `3px solid ${color}`,
      marginBottom: '12px'
    }}>
      <div style={{
        display: 'flex',
        justifyContent: 'space-between',
        marginBottom: '10px'
      }}>
        <div>
          <span style={{
            fontSize: '11px',
            color,
            background: `${color}1a`,
            padding: '2px 8px',
            borderRadius: '4px',
            marginRight: '8px'
          }}>
            {tag}
          </span>
          <span style={{ fontWeight: 600 }}>{element.name}</span>
        </div>
        <span style={{ color: '#555', fontSize: '12px' }}>
          {element.type} · {element.level}
        </span>
      </div>
      <div style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
        {Object.entries(element.properties).map(([key, val]) => (
          <div key={key} style={{
            display: 'flex',
            justifyContent: 'space-between',
            fontSize: '13px',
            color: '#aaa'
          }}>
            <span>{key}</span>
            <span>{String(val)}</span>
          </div>
        ))}
      </div>
    </div>
  )
}

function Row({ label, value }: { label: string; value: string }) {
  return (
    <div style={{ display: 'flex', justifyContent: 'space-between' }}>
      <span style={{ color: '#666' }}>{label}</span>
      <span style={{ color: '#aaa' }}>{value}</span>
    </div>
  )
}

const cardStyle: React.CSSProperties = {
  background: 'rgba(255,255,255,0.03)',
  border: '1px solid #1a1a1a',
  borderRadius: '8px',
  padding: '16px'
}

const buttonStyle = (bg: string): React.CSSProperties => ({
  padding: '10px 20px',
  background: bg,
  color: 'white',
  border: 'none',
  borderRadius: '6px',
  cursor: 'pointer',
  fontFamily: 'sans-serif',
  fontSize: '13px'
})

const linkStyle: React.CSSProperties = {
  color: '#4a90d9',
  fontSize: '13px',
  textDecoration: 'none'
}