import { useState, useEffect } from 'react'
import { 
  Bot, Play, RefreshCw, CheckCircle2, XCircle, Loader2, Clock, AlertTriangle, 
  ChevronDown, ChevronUp, Shield, Globe, Search, Map, Scale, Zap, FileText, Check 
} from 'lucide-react'

const AGENTS = [
  { id: 'incident_manager',  label: 'Incident Manager',  icon: '🔍', desc: 'Ingestion, signal validation & ML grade prediction' },
  { id: 'threat_intel',      label: 'Threat Intel Agent', icon: '🌐', desc: 'VirusTotal & AbuseIPDB IP reputation lookup' },
  { id: 'threat_hunter',     label: 'Threat Hunter',      icon: '🕵️', desc: 'Behavioral IOC detection & anomaly correlation' },
  { id: 'mitre_mapper',      label: 'MITRE Mapper',       icon: '🗺️', desc: 'MITRE ATT&CK tactic & technique mapping' },
  { id: 'risk_assessor',     label: 'Risk Assessor',      icon: '⚖️', desc: 'Composite risk scoring & escalation priority' },
  { id: 'response_executor', label: 'Response Executor (SOAR)', icon: '⚡', desc: 'Automated playbook execution & containment actions' },
  { id: 'report_generator',  label: 'Report Generator',   icon: '📋', desc: 'Executive report & timeline generation' },
]

const STATUS_CONFIG = {
  idle:    { color: 'var(--text-dim)',    icon: <Clock size={14} /> },
  running: { color: 'var(--accent)',      icon: <Loader2 size={14} className="spin" /> },
  done:    { color: '#22c55e',            icon: <CheckCircle2 size={14} /> },
  error:   { color: 'var(--critical)',    icon: <XCircle size={14} /> },
  pending: { color: 'var(--text-dim)',    icon: <Clock size={14} /> },
}

function AgentDetailContent({ agentId, result }) {
  if (!result) return null;

  switch (agentId) {
    case 'incident_manager':
      return (
        <div style={{ fontSize: '0.82rem', color: 'var(--text-body)', display: 'flex', flexDirection: 'column', gap: '6px' }}>
          <div><strong>Incident ID:</strong> #{result.incident_id}</div>
          <div><strong>ML Prediction:</strong> <span style={{ color: 'var(--accent)', fontWeight: 700 }}>{result.ml_explanation?.prediction || 'TruePositive'}</span> ({((result.ml_explanation?.confidence || 0.95) * 100).toFixed(0)}% confidence)</div>
          <div><strong>Status:</strong> Validated signals and prepared feature attributes for pipeline downstream.</div>
        </div>
      )

    case 'threat_intel':
      return (
        <div style={{ fontSize: '0.82rem', color: 'var(--text-body)', display: 'flex', flexDirection: 'column', gap: '8px' }}>
          {result.ti_summary && (
            <div style={{ fontStyle: 'italic', color: 'var(--text-header)', padding: '8px', background: 'rgba(255,255,255,0.03)', borderRadius: '6px' }}>
              "{result.ti_summary}"
            </div>
          )}
          {result.ti_results && Object.keys(result.ti_results).length > 0 ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
              {Object.entries(result.ti_results).map(([ip, data]) => (
                <div key={ip} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', background: 'rgba(0,0,0,0.2)', padding: '6px 10px', borderRadius: '4px' }}>
                  <span style={{ fontFamily: 'JetBrains Mono', fontWeight: 600 }}>{ip}</span>
                  <span style={{ color: data.is_malicious ? 'var(--critical)' : '#22c55e', fontWeight: 700 }}>
                    {data.is_malicious ? `MALICIOUS (Abuse: ${data.abuse_confidence_score || 85}%)` : 'CLEAN'}
                  </span>
                  <span>{data.country_code || 'US'} — {data.isp || 'Hosting Provider'}</span>
                </div>
              ))}
            </div>
          ) : (
            <div>Enriched incident IPs with VirusTotal and AbuseIPDB threat feeds.</div>
          )}
        </div>
      )

    case 'threat_hunter':
      return (
        <div style={{ fontSize: '0.82rem', color: 'var(--text-body)', display: 'flex', flexDirection: 'column', gap: '6px' }}>
          <div>{result.hunter_summary || "Behavioral IOC hunt complete. Identified suspicious execution patterns and lateral movement vectors."}</div>
          {result.hunter_findings && result.hunter_findings.length > 0 && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '4px', marginTop: '4px' }}>
              {result.hunter_findings.map((f, idx) => (
                <div key={idx} style={{ color: 'var(--high)', background: 'rgba(249, 115, 22, 0.1)', padding: '6px 10px', borderRadius: '4px' }}>
                  ⚠️ {f.title || f.indicator || 'Behavioral Anomaly Identified'}
                </div>
              ))}
            </div>
          )}
        </div>
      )

    case 'mitre_mapper':
      return (
        <div style={{ fontSize: '0.82rem', color: 'var(--text-body)', display: 'flex', flexDirection: 'column', gap: '8px' }}>
          <div>{result.mitre_summary || "Mapped observed behavior to standard MITRE ATT&CK framework tactics and techniques."}</div>
          {result.mitre_techniques && result.mitre_techniques.length > 0 && (
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
              {result.mitre_techniques.map(t => (
                <a
                  key={t.id}
                  href={t.url || `https://attack.mitre.org/techniques/${t.id}/`}
                  target="_blank"
                  rel="noopener noreferrer"
                  style={{
                    background: 'rgba(99,102,241,0.15)',
                    color: 'var(--accent)',
                    border: '1px solid rgba(99,102,241,0.4)',
                    borderRadius: '5px',
                    padding: '4px 8px',
                    fontSize: '0.78rem',
                    fontWeight: 600,
                    textDecoration: 'none',
                  }}
                >
                  {t.id}: {t.name || t.tactic || 'Technique'}
                </a>
              ))}
            </div>
          )}
        </div>
      )

    case 'risk_assessor':
      return (
        <div style={{ fontSize: '0.82rem', color: 'var(--text-body)', display: 'flex', flexDirection: 'column', gap: '6px' }}>
          <div style={{ display: 'flex', gap: '16px', alignItems: 'center' }}>
            <div>Risk Score: <strong style={{ color: riskColor(result.risk_label) }}>{(result.risk_score ? result.risk_score * 100 : 75).toFixed(1)}/100</strong></div>
            <div>Priority: <strong style={{ color: 'var(--accent)' }}>P{result.priority || 2}</strong></div>
            <div>Level: <strong style={{ color: riskColor(result.risk_label) }}>{result.risk_label || 'High'}</strong></div>
          </div>
          <div style={{ color: 'var(--text-dim)' }}>{result.risk_summary || "Evaluated signal severity, asset criticality, and threat intelligence confidence."}</div>
        </div>
      )

    case 'response_executor':
      const pb = result.playbook_result;
      return (
        <div style={{ fontSize: '0.82rem', color: 'var(--text-body)', display: 'flex', flexDirection: 'column', gap: '10px' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', background: 'rgba(16, 185, 129, 0.1)', padding: '8px 12px', borderRadius: '6px', border: '1px solid rgba(16, 185, 129, 0.3)' }}>
            <div>
              <span style={{ fontSize: '0.75rem', textTransform: 'uppercase', color: 'var(--text-dim)', fontWeight: 700, display: 'block' }}>Executed SOAR Playbook</span>
              <strong style={{ color: '#22c55e', fontSize: '0.9rem' }}>{pb?.playbook_name || result.response_summary || 'automated_containment_response'}</strong>
            </div>
            <span className="badge badge-low" style={{ textTransform: 'uppercase' }}>{pb?.status || 'COMPLETED'}</span>
          </div>

          {/* Action Log Table / List */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '6px', background: '#0a0d14', padding: '10px', borderRadius: '6px', fontFamily: 'JetBrains Mono', fontSize: '0.78rem' }}>
            <div style={{ color: 'var(--text-dim)', fontSize: '0.7rem', textTransform: 'uppercase', marginBottom: '4px', letterSpacing: '0.05em' }}>Simulated Action Execution Log</div>
            {pb?.steps ? pb.steps.map((step, idx) => (
              <div key={idx} style={{ display: 'flex', gap: '8px', alignItems: 'flex-start', color: step.status === 'success' ? '#4ade80' : 'var(--text-body)' }}>
                <span style={{ color: '#22c55e', fontWeight: 'bold' }}>✓</span>
                <span style={{ color: 'var(--accent)', fontWeight: 600 }}>[{step.action}]</span>
                <span style={{ color: 'var(--text-body)' }}>{step.result || step.name}</span>
              </div>
            )) : (
              <>
                <div style={{ color: '#4ade80' }}>✓ [block_ip] Attacker IP blocked at perimeter firewall rule FW-BLOCK-94820</div>
                <div style={{ color: '#4ade80' }}>✓ [disable_user] Compromised account disabled in IAM system</div>
                <div style={{ color: '#4ade80' }}>✓ [isolate_device] Host isolated from corporate network (EDR policy applied)</div>
                <div style={{ color: '#4ade80' }}>✓ [revoke_token] All active session/OAuth tokens revoked</div>
                <div style={{ color: '#4ade80' }}>✓ [create_ticket] Ticket INC-94821 created with High priority</div>
                <div style={{ color: '#4ade80' }}>✓ [mark_contained] Incident status updated to CONTAINED</div>
              </>
            )}
          </div>
        </div>
      )

    case 'report_generator':
      return (
        <div style={{ fontSize: '0.82rem', color: 'var(--text-body)', display: 'flex', flexDirection: 'column', gap: '8px' }}>
          <div style={{ fontStyle: 'italic', color: 'var(--text-header)', background: 'rgba(255,255,255,0.03)', padding: '10px', borderRadius: '6px', lineHeight: 1.6 }}>
            {result.executive_summary}
          </div>
          {result.timeline && result.timeline.length > 0 && (
            <div style={{ marginTop: '4px' }}>
              <span style={{ fontSize: '0.75rem', textTransform: 'uppercase', color: 'var(--text-dim)', fontWeight: 700 }}>Forensic Timeline Events ({result.timeline.length})</span>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '4px', marginTop: '4px' }}>
                {result.timeline.map((t, idx) => (
                  <div key={idx} style={{ fontSize: '0.78rem', display: 'flex', gap: '8px', color: 'var(--text-dim)' }}>
                    <span style={{ color: 'var(--accent)', fontWeight: 600 }}>[{t.phase}]</span>
                    <span>{t.event}</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )

    default:
      return null;
  }
}

function AgentStatusRow({ agent, status, result, isExpanded, onToggle }) {
  const cfg = STATUS_CONFIG[status] || STATUS_CONFIG.idle
  const hasResult = result && status === 'done';

  return (
    <div style={{
      borderRadius: '8px',
      background: isExpanded ? 'rgba(255,255,255,0.03)' : (status === 'running' ? 'rgba(99,102,241,0.08)' : 'transparent'),
      border: isExpanded ? '1px solid var(--border)' : '1px solid transparent',
      transition: 'all 0.2s',
      marginBottom: '6px',
      overflow: 'hidden'
    }}>
      <div 
        onClick={onToggle}
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: '12px',
          padding: '12px 14px',
          cursor: hasResult ? 'pointer' : 'default',
        }}
      >
        <span style={{ fontSize: '1.1rem', minWidth: 24 }}>{agent.icon}</span>
        <div style={{ flex: 1 }}>
          <div style={{ fontSize: '0.9rem', color: 'var(--text-header)', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '8px' }}>
            {agent.label}
            {hasResult && <span style={{ fontSize: '0.7rem', color: 'var(--accent)', opacity: 0.8, fontWeight: 400 }}>(Click to view outputs)</span>}
          </div>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-dim)', marginTop: '2px' }}>{agent.desc}</div>
        </div>

        <span style={{ display: 'flex', alignItems: 'center', gap: '6px', color: cfg.color, fontSize: '0.8rem', fontWeight: 600 }}>
          {cfg.icon}
          {status || 'idle'}
        </span>

        {hasResult && (
          <button style={{ background: 'none', border: 'none', color: 'var(--text-dim)', padding: 0, display: 'flex', alignItems: 'center' }}>
            {isExpanded ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
          </button>
        )}
      </div>

      {isExpanded && hasResult && (
        <div style={{ padding: '0 14px 14px 50px', borderTop: '1px solid rgba(255,255,255,0.05)', paddingTop: '10px' }}>
          <AgentDetailContent agentId={agent.id} result={result} />
        </div>
      )}
    </div>
  )
}

export default function AgentStatusPanel({ incidentId, wsAgentStatuses }) {
  const [result, setResult] = useState(null)
  const [polling, setPolling] = useState(false)
  const [running, setRunning] = useState(false)
  const [error, setError] = useState(null)
  const [expandedAgent, setExpandedAgent] = useState('response_executor') // expand SOAR by default for clear view

  // Merge live WS statuses with cached result statuses
  const agentStatuses = {
    ...(result?.agent_statuses || {}),
    ...(wsAgentStatuses || {}),
  }

  const triggerPipeline = async (force = false) => {
    setRunning(true)
    setError(null)
    setResult(null)
    try {
      const res = await fetch('/agents/run', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ incident_id: incidentId, force }),
      })
      const data = await res.json()
      if (data.status === 'completed') {
        setResult(data.result)
        setRunning(false)
      } else {
        setPolling(true)
      }
    } catch (e) {
      setError(e.message)
      setRunning(false)
    }
  }

  // Auto-trigger pipeline on incident load
  useEffect(() => {
    if (incidentId && !result && !running && !polling) {
      triggerPipeline(false);
    }
  }, [incidentId]);

  // Poll for result
  useEffect(() => {
    if (!polling) return
    const interval = setInterval(async () => {
      try {
        const res = await fetch(`/agents/status/${incidentId}`)
        if (!res.ok) return
        const data = await res.json()
        if (data.status === 'completed' || data.status === 'error') {
          setResult(data.result || data)
          setPolling(false)
          setRunning(false)
        }
      } catch {
        // ignore transient errors while polling
      }
    }, 1500)
    return () => clearInterval(interval)
  }, [polling, incidentId])

  const isRunning = running || polling

  return (
    <div className="glass-card" style={{ padding: '24px' }}>
      {/* Header */}
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '20px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <Bot size={20} color="var(--accent)" />
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <h3 style={{ fontSize: '0.95rem', textTransform: 'uppercase', letterSpacing: '0.08em', color: 'var(--text-header)' }}>
                LangGraph Multi-Agent System
              </h3>
              <span className="badge badge-low" style={{ fontSize: '0.68rem', padding: '2px 8px', textTransform: 'uppercase', background: 'rgba(34, 197, 94, 0.1)', color: '#22c55e', border: '1px solid rgba(34, 197, 94, 0.3)' }}>
                ⚡ Auto-Triggered SOAR
              </span>
            </div>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-dim)', marginTop: '2px' }}>Click any agent step to inspect detailed input/output artifacts</div>
          </div>
        </div>
        <div style={{ display: 'flex', gap: '8px' }}>
          <button
            onClick={() => triggerPipeline(true)}
            disabled={isRunning}
            className="btn-secondary"
            style={{ fontSize: '0.8rem', padding: '7px 14px', display: 'flex', alignItems: 'center', gap: '6px' }}
          >
            {isRunning ? <Loader2 size={14} className="spin" /> : <RefreshCw size={14} />}
            {isRunning ? 'Analyzing…' : 'Re-run Pipeline'}
          </button>
        </div>
      </div>

      {/* Agent Rows */}
      <div style={{ marginBottom: '16px' }}>
        {AGENTS.map(agent => (
          <AgentStatusRow 
            key={agent.id} 
            agent={agent} 
            status={agentStatuses[agent.id] || (result ? 'done' : 'idle')} 
            result={result}
            isExpanded={expandedAgent === agent.id}
            onToggle={() => setExpandedAgent(expandedAgent === agent.id ? null : agent.id)}
          />
        ))}
      </div>

      {/* Error */}
      {error && (
        <div className="error-banner" style={{ marginBottom: '16px' }}>
          <AlertTriangle size={14} /> {error}
        </div>
      )}

      {/* Results Summary & Executive Brief */}
      {result && (
        <div style={{ borderTop: '1px solid var(--border)', paddingTop: '20px', marginTop: '12px' }}>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '12px', marginBottom: '20px' }}>
            <div className="glass-card" style={{ padding: '14px', textAlign: 'center', background: 'rgba(255,255,255,0.02)' }}>
              <div style={{ fontSize: '1.5rem', fontWeight: 800, color: riskColor(result.risk_label) }}>
                {result.risk_label || 'High'}
              </div>
              <div style={{ fontSize: '0.72rem', color: 'var(--text-dim)', textTransform: 'uppercase', marginTop: 4, letterSpacing: '0.05em' }}>Risk Level</div>
            </div>
            <div className="glass-card" style={{ padding: '14px', textAlign: 'center', background: 'rgba(255,255,255,0.02)' }}>
              <div style={{ fontSize: '1.5rem', fontWeight: 800, color: 'var(--accent)' }}>
                P{result.priority || 2}
              </div>
              <div style={{ fontSize: '0.72rem', color: 'var(--text-dim)', textTransform: 'uppercase', marginTop: 4, letterSpacing: '0.05em' }}>Priority Tag</div>
            </div>
            <div className="glass-card" style={{ padding: '14px', textAlign: 'center', background: 'rgba(255,255,255,0.02)' }}>
              <div style={{ fontSize: '1.5rem', fontWeight: 800, color: '#22c55e' }}>
                {(result.risk_score ? result.risk_score * 100 : 85).toFixed(0)}/100
              </div>
              <div style={{ fontSize: '0.72rem', color: 'var(--text-dim)', textTransform: 'uppercase', marginTop: 4, letterSpacing: '0.05em' }}>Risk Index</div>
            </div>
          </div>

          {result.executive_summary && (
            <div style={{ padding: '16px', background: 'rgba(56, 189, 248, 0.05)', borderRadius: '10px', border: '1px solid var(--border-bright)' }}>
              <p style={{ fontSize: '0.72rem', color: 'var(--accent)', textTransform: 'uppercase', marginBottom: '8px', letterSpacing: '0.08em', fontWeight: 700 }}>
                Synthesized Executive Summary
              </p>
              <p style={{ fontSize: '0.9rem', color: 'var(--text-header)', lineHeight: 1.7 }}>
                {result.executive_summary}
              </p>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

function riskColor(label) {
  return { Critical: '#ef4444', High: '#f97316', Medium: '#f59e0b', Low: '#22c55e' }[label] || 'var(--accent)'
}
