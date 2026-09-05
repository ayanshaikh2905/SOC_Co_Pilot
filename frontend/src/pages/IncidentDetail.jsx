import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import CopilotChat from '../components/CopilotChat'
import IncidentTimeline from '../components/IncidentTimeline'
import EntityGraph from '../components/EntityGraph'
import AgentStatusPanel from '../components/AgentStatusPanel'
import ThreatHuntingPanel from '../components/ThreatHuntingPanel'
import ShapPanel from '../components/ShapPanel'
import { useWebSocket } from '../hooks/useWebSocket'
import { ChevronLeft, Info, AlertOctagon, Activity, Cpu, ShieldCheck, Maximize2, Minimize2 } from 'lucide-react'

export default function IncidentDetail() {
    const { incidentId } = useParams()
    const navigate = useNavigate()
    const { getAgentStatuses } = useWebSocket()
    const wsAgentStatuses = getAgentStatuses(parseInt(incidentId))

    const [incident, setIncident] = useState(null)
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState(null)
    const [llmResult, setLlmResult] = useState(null)
    const [llmLoading, setLlmLoading] = useState(false)
    const [llmError, setLlmError] = useState(null)
    const [chatExpanded, setChatExpanded] = useState(false)
    const [isAnimated, setIsAnimated] = useState(false)

    useEffect(() => {
        setLoading(true)
        fetch(`/incidents/${incidentId}`)
            .then(r => { if (!r.ok) throw new Error(`HTTP ${r.status}`); return r.json() })
            .then(data => { setIncident(data); setLoading(false) })
            .catch(e => { setError(e.message); setLoading(false) })
        
        const t = setTimeout(() => setIsAnimated(true), 500)
        return () => clearTimeout(t)
    }, [incidentId])

    const generateSummary = async () => {
        setLlmLoading(true)
        setLlmError(null)
        setLlmResult(null)
        try {
            const r = await fetch(`/incidents/${incidentId}/summarize`, { method: 'POST' })
            if (!r.ok) throw new Error(`HTTP ${r.status}`)
            const data = await r.json()
            setLlmResult(data)
        } catch (e) {
            setLlmError(`LLM request failed: ${e.message}`)
        } finally {
            setLlmLoading(false)
        }
    }

    if (loading) return (
        <div className="state-message">
            <div className="spinner" style={{ width: 32, height: 32 }} />
            Loading incident…
        </div>
    )
    if (error) return <div className="error-banner">⚠ {error}</div>
    if (!incident) return null

    const sevClass = (incident.highest_severity || 'none').toLowerCase()

    return (
        <div className={isAnimated ? "" : "animate-in"}>
            {/* ── Header ── */}
            <header style={{ marginBottom: '40px' }}>
                <button 
                  onClick={() => navigate('/dashboard')}
                  style={{ 
                    background: 'none', 
                    border: 'none', 
                    color: 'var(--accent)', 
                    display: 'flex', 
                    alignItems: 'center', 
                    gap: '4px', 
                    cursor: 'pointer',
                    fontSize: '0.85rem',
                    fontWeight: '700',
                    textTransform: 'uppercase',
                    letterSpacing: '0.05em',
                    marginBottom: '20px',
                    padding: 0
                  }}
                >
                    <ChevronLeft size={16} /> Analyst Dashboard
                </button>
                
                <div style={{ display: 'grid', gridTemplateColumns: '1fr auto', alignItems: 'center', gap: '40px' }}>
                    <div>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '16px', marginBottom: '12px' }}>
                            <h2 style={{ fontSize: '2.5rem', fontWeight: '800', color: 'var(--text-header)', letterSpacing: '-0.02em' }}>
                                Incident <span style={{ color: 'var(--accent)' }}>#{incident.IncidentId}</span>
                            </h2>
                            <div style={{ display: 'flex', gap: '8px' }}>
                                <span className={`badge badge-${getSeverityClass(incident.IncidentGrade)}`} style={{ padding: '6px 12px' }}>{incident.IncidentGrade}</span>
                                <span className="badge" style={{ background: 'rgba(255,255,255,0.05)', color: 'var(--text-body)', border: '1px solid var(--border)', padding: '6px 12px' }}>
                                    {incident.highest_severity} Enforcement
                                </span>
                            </div>
                        </div>
                        <p style={{ color: 'var(--text-dim)', fontSize: '1.05rem', maxWidth: '800px', lineHeight: '1.5' }}>
                            Forensic correlation of <span style={{ color: 'var(--text-header)', fontWeight: '600' }}>{incident.alert_count} signals</span> across 
                            <span style={{ color: 'var(--text-header)', fontWeight: '600' }}> {incident.unique_ips.length} unique endpoints</span>. 
                            Detected <span style={{ color: 'var(--accent)', fontWeight: '600' }}>{new Date().toLocaleDateString()}</span>.
                        </p>
                    </div>

                    <div className="glass-card" style={{ padding: '20px 32px', display: 'flex', gap: '40px', textAlign: 'center', background: 'rgba(255,255,255,0.02)' }}>
                        <div>
                            <div style={{ fontSize: '0.7rem', color: 'var(--text-dim)', textTransform: 'uppercase', fontWeight: '700', letterSpacing: '0.1em', marginBottom: '8px' }}>Logic Flags</div>
                            <div style={{ fontSize: '1.75rem', fontWeight: '900', color: (incident.flags?.length || 0) > 3 ? 'var(--critical)' : 'var(--text-header)' }}>
                                {incident.flags?.length || 0}
                            </div>
                        </div>
                        <div style={{ width: '1px', background: 'var(--border)' }} />
                        <div>
                            <div style={{ fontSize: '0.7rem', color: 'var(--text-dim)', textTransform: 'uppercase', fontWeight: '700', letterSpacing: '0.1em', marginBottom: '8px' }}>Suspicion Index</div>
                            <div style={{ fontSize: '1.75rem', fontWeight: '900', color: 'var(--high)' }}>
                                {((incident.max_suspicion || 0) * 100).toFixed(0)}%
                            </div>
                        </div>
                    </div>
                </div>
            </header>

            {/* ── Context + Flags ── */}
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 420px', gap: '32px', marginBottom: '32px' }}>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '32px' }}>
                    {/* Entity Map */}
                    <div className="glass-card" style={{ padding: '24px' }}>
                         <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '20px' }}>
                            <Activity size={18} color="var(--accent)" />
                            <h3 style={{ fontSize: '0.9rem', textTransform: 'uppercase', color: 'var(--text-header)' }}>Attack Propagation Graph</h3>
                        </div>
                        <EntityGraph incidentId={incident.IncidentId} alerts={incident.alerts} />
                    </div>

                    {/* Agent Status Panel */}
                    <AgentStatusPanel incidentId={parseInt(incidentId)} wsAgentStatuses={wsAgentStatuses} />

                    {/* Threat Hunting & Cyber Kill Chain */}
                    <ThreatHuntingPanel incidentId={parseInt(incidentId)} incident={incident} />

                    {/* ML Explainability (SHAP) */}
                    <ShapPanel incidentId={parseInt(incidentId)} />

                    {/* Timeline */}
                    <div className="glass-card" style={{ padding: '24px' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '20px' }}>
                            <Activity size={18} color="var(--accent)" />
                            <h3 style={{ fontSize: '0.9rem', textTransform: 'uppercase', color: 'var(--text-header)' }}>Alert Timeline</h3>
                        </div>
                        <IncidentTimeline alerts={incident.alerts} />
                    </div>

                     {/* Alerts table */}
                    <div className="glass-card" style={{ padding: '0px', overflow: 'hidden' }}>
                        <div style={{ padding: '20px', borderBottom: '1px solid var(--border)' }}>
                            <h3 style={{ fontSize: '0.9rem', textTransform: 'uppercase', color: 'var(--text-header)' }}>Evidence Log</h3>
                        </div>
                        <div className="data-table-container" style={{ border: 'none', borderRadius: 0 }}>
                            <table className="data-table">
                                <thead>
                                    <tr>
                                        <th>Alert Title</th>
                                        <th>Category</th>
                                        <th>IP</th>
                                        <th>Country</th>
                                        <th>Suspicion</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {incident.alerts.map((a, i) => (
                                        <tr key={i}>
                                            <td style={{ fontWeight: '500', color: 'var(--text-header)' }}>{a.AlertTitle}</td>
                                            <td><span style={{ fontSize: '0.75rem', opacity: 0.8 }}>{a.Category}</span></td>
                                            <td style={{ fontFamily: 'JetBrains Mono', fontSize: '0.8rem' }}>{a.IpAddress || 'Internal'}</td>
                                            <td>{a.CountryCode || '—'}</td>
                                            <td>
                                                <span style={{ fontWeight: '700', color: suspicionColour(a.SuspicionLevel) }}>
                                                    {((a.SuspicionLevel || 0) * 100).toFixed(0)}%
                                                </span>
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>

                <aside style={{ 
                    display: 'flex', 
                    flexDirection: 'column', 
                    gap: '32px',
                    position: 'sticky',
                    top: '32px',
                    height: 'calc(100vh - 64px)',
                    overflowY: 'auto',
                    paddingRight: '4px' // prevent scrollbar overlap
                }}>
                    {/* Flags */}
                    <div className="glass-card" style={{ padding: '24px' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '20px' }}>
                            <AlertOctagon size={18} color="var(--critical)" />
                            <h3 style={{ fontSize: '0.9rem', textTransform: 'uppercase', color: 'var(--text-header)' }}>Detections ({incident.flags.length})</h3>
                        </div>
                        {incident.flags.length === 0 ? (
                            <div style={{ color: 'var(--text-dim)', fontSize: '0.85rem' }}>No automated triggers.</div>
                        ) : (
                            <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                                {incident.flags.map((f, i) => (
                                    <div key={i} style={{ padding: '12px', background: 'rgba(255,255,255,0.03)', borderRadius: '8px', borderLeft: `3px solid var(--${f.severity.toLowerCase()})` }}>
                                        <div style={{ fontSize: '0.85rem', fontWeight: '700', color: 'var(--text-header)', marginBottom: '4px' }}>{f.rule_name}</div>
                                        <p style={{ fontSize: '0.75rem', color: 'var(--text-dim)', lineHeight: '1.4' }}>{f.description}</p>
                                    </div>
                                ))}
                            </div>
                        )}
                    </div>

                    {/* LLM Summary */}
                    <div className="glass-card" style={{ padding: '24px', border: '1px solid var(--accent-glow)' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '20px' }}>
                            <Cpu size={18} color="var(--accent)" />
                            <h3 style={{ fontSize: '0.9rem', textTransform: 'uppercase', color: 'var(--text-header)' }}>Co-Pilot Insight</h3>
                        </div>

                        {!llmResult && !llmLoading && (
                            <button className="llm-trigger-btn" onClick={generateSummary} style={{ width: '100%', marginBottom: 0 }}>
                                ✦ Build Situation Report
                            </button>
                        )}

                        {llmLoading && (
                            <div style={{ display: 'flex', alignItems: 'center', gap: '12px', padding: '12px', color: 'var(--text-dim)' }}>
                                <div className="spinner" />
                                <span style={{ fontSize: '0.85rem' }}>Analyzing forensics...</span>
                            </div>
                        )}

                        {llmError && (
                            <div className="error-banner" style={{ marginTop: '10px', fontSize: '0.8rem', padding: '12px' }}>
                                ⚠ {llmError}
                                <button onClick={generateSummary} style={{ marginLeft: '10px', background: 'none', border: 'none', color: 'var(--accent)', cursor: 'pointer', textDecoration: 'underline', fontSize: '0.8rem' }}>
                                    Retry
                                </button>
                            </div>
                        )}

                        {llmResult && (
                            <div style={{ display: 'flex', flexDirection: 'column', gap: '24px', animation: 'fadeIn 0.5s ease-out' }}>
                                {/* Confidence & Priority Row */}
                                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', paddingBottom: '16px', borderBottom: '1px solid var(--border)' }}>
                                    <div>
                                        <div style={{ fontSize: '0.65rem', textTransform: 'uppercase', color: 'var(--text-dim)', fontWeight: '700', marginBottom: '4px' }}>Confidence Level</div>
                                        <span className={`badge badge-${llmResult.confidence_level?.toLowerCase() || 'medium'}`} style={{ fontSize: '0.75rem' }}>
                                            {llmResult.confidence_level}
                                        </span>
                                    </div>
                                    <div style={{ textAlign: 'right' }}>
                                        <div style={{ fontSize: '0.65rem', textTransform: 'uppercase', color: 'var(--text-dim)', fontWeight: '700', marginBottom: '4px' }}>Priority</div>
                                        <span style={{ 
                                            fontWeight: '800', 
                                            color: llmResult.escalation_priority === 'P1' ? 'var(--critical)' : 'var(--text-header)',
                                            fontSize: '1.1rem'
                                        }}>
                                            {llmResult.escalation_priority}
                                        </span>
                                    </div>
                                </div>

                                {/* Summary */}
                                <div>
                                    <h4 style={{ fontSize: '0.7rem', textTransform: 'uppercase', color: 'var(--accent)', marginBottom: '8px', letterSpacing: '0.05em' }}>Situation Report</h4>
                                    <p style={{ fontSize: '0.9rem', lineHeight: '1.7', color: 'var(--text-header)', fontWeight: '400' }}>
                                        {llmResult.situation_summary}
                                    </p>
                                </div>

                                {/* Assets */}
                                {llmResult.affected_assets?.length > 0 && (
                                    <div>
                                        <h4 style={{ fontSize: '0.7rem', textTransform: 'uppercase', color: 'var(--text-dim)', marginBottom: '12px', fontWeight: '700' }}>Affected Entities</h4>
                                        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
                                            {llmResult.affected_assets.map((asset, idx) => {
                                                const isObj = typeof asset === 'object' && asset !== null;
                                                const type = isObj ? asset.asset_type : 'Asset';
                                                const id = isObj ? asset.asset_id : asset;
                                                return (
                                                    <div key={idx} className="glass-card" style={{ 
                                                        padding: '6px 12px', 
                                                        fontSize: '0.75rem', 
                                                        display: 'flex', 
                                                        alignItems: 'center', 
                                                        gap: '8px', 
                                                        background: 'rgba(255,255,255,0.03)',
                                                        fontFamily: 'JetBrains Mono',
                                                        borderRadius: '6px'
                                                    }}>
                                                        <span style={{ color: 'var(--accent)', fontWeight: '700', opacity: 0.8 }}>{type}:</span>
                                                        <span style={{ color: 'var(--text-header)' }}>{id}</span>
                                                    </div>
                                                );
                                            })}
                                        </div>
                                    </div>
                                )}

                                {/* Next Steps */}
                                <div style={{ padding: '20px', background: 'rgba(56, 189, 248, 0.05)', borderRadius: '12px', border: '1px solid var(--border-bright)', boxShadow: '0 4px 20px rgba(0,0,0,0.2)' }}>
                                    <h4 style={{ fontSize: '0.7rem', textTransform: 'uppercase', color: 'var(--text-header)', marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
                                        <ShieldCheck size={14} color="var(--accent)" /> Recommended Remediation
                                    </h4>
                                    <ul style={{ listStyle: 'none', padding: 0, margin: 0, display: 'flex', flexDirection: 'column', gap: '12px' }}>
                                        {llmResult.recommended_remediation?.map((step, idx) => (
                                            <li key={idx} style={{ fontSize: '0.85rem', color: 'white', display: 'flex', gap: '12px' }}>
                                                <span style={{ color: 'var(--accent)', fontWeight: 'bold' }}>{idx + 1}.</span>
                                                <span style={{ lineHeight: '1.4' }}>{step}</span>
                                            </li>
                                        ))}
                                    </ul>
                                </div>

                                <button 
                                    className="llm-trigger-btn" 
                                    onClick={generateSummary} 
                                    style={{ 
                                        padding: '10px', 
                                        fontSize: '0.75rem', 
                                        background: 'rgba(255,255,255,0.02)', 
                                        border: '1px solid var(--border)' 
                                    }}
                                    onMouseEnter={(e) => e.currentTarget.style.borderColor = 'var(--accent)'}
                                    onMouseLeave={(e) => e.currentTarget.style.borderColor = 'var(--border)'}
                                >
                                    ↻ Regenerate Intelligence
                                </button>
                            </div>
                        )}
                    </div>

                    {/* Chat */}
                    <div 
                        className="glass-card" 
                        style={chatExpanded ? {
                            position: 'fixed',
                            top: 0,
                            bottom: 0,
                            left: 0,
                            right: 0,
                            zIndex: 99999,
                            padding: '40px',
                            display: 'flex',
                            flexDirection: 'column',
                            alignItems: 'center',
                            background: 'var(--bg-deep)',
                            border: 'none',
                            borderRadius: 0
                        } : {
                            padding: '24px', 
                            height: '400px', 
                            display: 'flex', 
                            flexDirection: 'column' 
                        }}
                    >
                         <div style={{ 
                             display: 'flex', 
                             justifyContent: 'space-between', 
                             alignItems: 'center', 
                             marginBottom: '20px',
                             width: '100%',
                             maxWidth: chatExpanded ? '800px' : 'none'
                         }}>
                             <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                                <ShieldCheck size={18} color="var(--accent)" />
                                <h3 style={{ fontSize: '0.9rem', textTransform: 'uppercase', color: 'var(--text-header)' }}>Interactive Analyst</h3>
                            </div>
                            <button 
                                onClick={() => setChatExpanded(!chatExpanded)} 
                                style={{ background: 'none', border: 'none', color: 'var(--text-dim)', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '8px', fontSize: '0.8rem', textTransform: 'uppercase', fontWeight: 'bold' }}
                            >
                                {chatExpanded ? <><Minimize2 size={16} /> Collapse</> : <><Maximize2 size={16} /> Expand</>}
                            </button>
                        </div>
                        <div style={{ 
                            flex: 1, 
                            overflow: 'hidden', 
                            display: 'flex', 
                            flexDirection: 'column', 
                            minHeight: 0,
                            width: '100%',
                            maxWidth: chatExpanded ? '800px' : 'none'
                        }}>
                            <CopilotChat incidentId={incidentId} />
                        </div>
                    </div>
                </aside>
            </div>
        </div>
    )
}

/* ── Helpers ── */
function suspicionColour(v) {
    if (v >= 0.7) return 'var(--critical)'
    if (v >= 0.5) return 'var(--high)'
    if (v >= 0.3) return 'var(--medium)'
    return 'var(--low)'
}

function getSeverityClass(grade) {
    const map = { TruePositive: 'critical', BenignPositive: 'low', FalsePositive: 'dim' }
    return map[grade] || 'none'
}
