'use client'

import { useEffect, useState } from 'react'
import Link from 'next/link'

interface Job {
  job_id: string
  type: string
  status: string
  duration_ms: number | null
  error: string | null
  timestamp: string
}

interface AgentStatus {
  running_jobs: Job[]
  completed_jobs: Job[]
  failed_jobs: Job[]
  total_processed: number
}

interface RuntimeHealth {
  ollama_running: boolean
}

interface NodeStatus {
  registered: boolean
  device_id: string | null
  last_heartbeat: string | null
}

const AGENT_URL = 'http://localhost:8001'

export default function Dashboard() {
  const [agentStatus, setAgentStatus] = useState<AgentStatus | null>(null)
  const [runtimeHealth, setRuntimeHealth] = useState<RuntimeHealth | null>(null)
  const [nodeStatus, setNodeStatus] = useState<NodeStatus | null>(null)
  const [lastUpdated, setLastUpdated] = useState<string>('')
  const [agentOnline, setAgentOnline] = useState(false)

  const fetchData = async () => {
    try {
      const [statusRes, healthRes, nodeRes] = await Promise.all([
        fetch(`${AGENT_URL}/agent/status`),
        fetch(`${AGENT_URL}/agent/runtime-health`),
        fetch(`${AGENT_URL}/agent/node-status`)
      ])

      if (statusRes.ok) setAgentStatus(await statusRes.json())
      if (healthRes.ok) setRuntimeHealth(await healthRes.json())
      if (nodeRes.ok) setNodeStatus(await nodeRes.json())

      setAgentOnline(true)
      setLastUpdated(new Date().toLocaleTimeString())
    } catch {
      setAgentOnline(false)
    }
  }

  useEffect(() => {
    const interval = setInterval(fetchData, 5000)
    setTimeout(fetchData,0)
    return () => clearInterval(interval)
  }, [])

  const statusColor = (status: string) => {
    if (status === 'completed') return '#33cc66'
    if (status === 'failed') return '#ff3333'
    if (status === 'processing') return '#4a90d9'
    return '#888'
  }

  const formatDuration = (ms: number | null) => {
    if (!ms) return '—'
    if (ms < 1000) return `${ms}ms`
    return `${(ms / 1000).toFixed(1)}s`
  }

  const formatTime = (timestamp: string) => {
    return new Date(timestamp).toLocaleTimeString()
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
          <h1 style={{ margin: 0, fontSize: '22px' }}>Processing Dashboard</h1>
          <p style={{ margin: '4px 0 0 0', color: '#666', fontSize: '13px' }}>
            Krafzen Local Agent
          </p>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          {lastUpdated && (
            <span style={{ color: '#555', fontSize: '12px' }}>
              Updated {lastUpdated}
            </span>
          )}
          <div style={{
            display: 'flex',
            alignItems: 'center',
            gap: '6px',
            padding: '6px 12px',
            background: agentOnline ? 'rgba(51,204,102,0.1)' : 'rgba(255,51,51,0.1)',
            border: `1px solid ${agentOnline ? '#33cc66' : '#ff3333'}`,
            borderRadius: '20px',
            fontSize: '12px',
            color: agentOnline ? '#33cc66' : '#ff3333'
          }}>
            <div style={{
              width: '6px',
              height: '6px',
              borderRadius: '50%',
              background: agentOnline ? '#33cc66' : '#ff3333'
            }} />
            {agentOnline ? 'Agent Online' : 'Agent Offline'}
          </div>
        </div>
      </div>

      {/* status cards */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(4, 1fr)',
        gap: '16px',
        marginBottom: '24px'
      }}>
        <StatCard
          label="Running Jobs"
          value={agentStatus?.running_jobs.length ?? '—'}
          color="#4a90d9"
        />
        <StatCard
          label="Completed Jobs"
          value={agentStatus?.completed_jobs.length ?? '—'}
          color="#33cc66"
        />
        <StatCard
          label="Failed Jobs"
          value={agentStatus?.failed_jobs.length ?? '—'}
          color="#ff3333"
        />
        <StatCard
          label="Total Processed"
          value={agentStatus?.total_processed ?? '—'}
          color="#ffaa00"
        />
      </div>

      {/* system status row */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: '1fr 1fr',
        gap: '16px',
        marginBottom: '24px'
      }}>
        {/* ollama status */}
        <div style={cardStyle}>
          <h3 style={cardTitleStyle}>AI Runtime</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
            <StatusRow
              label="Ollama"
              value={runtimeHealth?.ollama_running ? 'Running' : 'Offline'}
              color={runtimeHealth?.ollama_running ? '#33cc66' : '#ff3333'}
            />
            <StatusRow
              label="Local AI Endpoint"
              value={agentOnline ? 'localhost:8000' : 'Unreachable'}
              color={agentOnline ? '#33cc66' : '#ff3333'}
            />
          </div>
        </div>

        {/* node status */}
        <div style={cardStyle}>
          <h3 style={cardTitleStyle}>Node Status</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
            <StatusRow
              label="Registered"
              value={nodeStatus?.registered ? 'Yes' : 'No'}
              color={nodeStatus?.registered ? '#33cc66' : '#ff3333'}
            />
            <StatusRow
              label="Device ID"
              value={nodeStatus?.device_id ?? '—'}
              color="#aaa"
            />
            <StatusRow
              label="Last Heartbeat"
              value={nodeStatus?.last_heartbeat ?? '—'}
              color="#aaa"
            />
          </div>
        </div>
      </div>

      {/* job history table */}
      <div style={cardStyle}>
        <h3 style={cardTitleStyle}>Job History</h3>
        {!agentStatus || agentStatus.total_processed === 0 ? (
          <p style={{ color: '#555', fontSize: '13px', margin: 0 }}>
            No jobs processed yet.
          </p>
        ) : (
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '13px' }}>
            <thead>
              <tr style={{ color: '#555', textAlign: 'left' }}>
                <th style={thStyle}>Job ID</th>
                <th style={thStyle}>Type</th>
                <th style={thStyle}>Status</th>
                <th style={thStyle}>Duration</th>
                <th style={thStyle}>Time</th>
                <th style={thStyle}>Error</th>
              </tr>
            </thead>
            <tbody>
              {[
                ...(agentStatus?.running_jobs ?? []),
                ...(agentStatus?.completed_jobs ?? []),
                ...(agentStatus?.failed_jobs ?? [])
              ]
                .sort((a, b) => new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime())
                .map(job => (
                  <tr key={job.job_id} style={{ borderTop: '1px solid #1a1a1a' }}>
                    <td style={tdStyle}>{job.job_id}</td>
                    <td style={tdStyle}>
                      <span style={{
                        padding: '2px 8px',
                        background: '#1a1a1a',
                        borderRadius: '4px',
                        fontSize: '11px'
                      }}>
                        {job.type}
                      </span>
                    </td>
                    <td style={tdStyle}>
                      <span style={{ color: statusColor(job.status) }}>
                        {job.status}
                      </span>
                    </td>
                    <td style={tdStyle}>{formatDuration(job.duration_ms)}</td>
                    <td style={tdStyle}>{formatTime(job.timestamp)}</td>
                    <td style={{ ...tdStyle, color: '#ff3333', fontSize: '11px' }}>
                      {job.error ?? '—'}
                    </td>
                  </tr>
                ))}
            </tbody>
          </table>
        )}
      </div>

      {/* back to viewer */}
      <div style={{ marginTop: '20px' }}>
        <Link
          href="/"
          style={{
            color: '#4a90d9',
            fontSize: '13px',
            textDecoration: 'none'
          }}
        >
          ← Back to Viewer
        </Link>
      </div>
    </main>
  )
}

function StatCard({ label, value, color }: { label: string; value: string | number; color: string }) {
  return (
    <div style={{
      ...cardStyle,
      textAlign: 'center'
    }}>
      <div style={{ fontSize: '32px', fontWeight: 700, color }}>{value}</div>
      <div style={{ fontSize: '12px', color: '#666', marginTop: '4px' }}>{label}</div>
    </div>
  )
}

function StatusRow({ label, value, color }: { label: string; value: string; color: string }) {
  return (
    <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '13px' }}>
      <span style={{ color: '#666' }}>{label}</span>
      <span style={{ color }}>{value}</span>
    </div>
  )
}

const cardStyle: React.CSSProperties = {
  background: 'rgba(255,255,255,0.03)',
  border: '1px solid #1a1a1a',
  borderRadius: '8px',
  padding: '16px'
}

const cardTitleStyle: React.CSSProperties = {
  margin: '0 0 14px 0',
  fontSize: '13px',
  color: '#555',
  textTransform: 'uppercase',
  letterSpacing: '0.05em'
}

const thStyle: React.CSSProperties = {
  padding: '8px 12px',
  fontWeight: 400,
  fontSize: '11px',
  textTransform: 'uppercase',
  letterSpacing: '0.05em'
}

const tdStyle: React.CSSProperties = {
  padding: '10px 12px',
  color: '#aaa'
}