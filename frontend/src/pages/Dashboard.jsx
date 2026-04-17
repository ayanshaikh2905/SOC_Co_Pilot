import { useState, useEffect, useCallback, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import { useWebSocket } from '../hooks/useWebSocket'
import SuspicionBar from '../components/SuspicionBar'
import AlertSidebar from '../components/AlertSidebar'
import AttackMap from '../components/AttackMap'
import LiveAlertsChart from '../components/LiveAlertsChart'
import ThreatPieChart from '../components/ThreatPieChart'
import CategoryBarChart from '../components/CategoryBarChart'
import { Shield, LayoutDashboard, Activity, AlertTriangle } from 'lucide-react'

const GRADES = ['', 'TruePositive', 'BenignPositive', 'FalsePositive']

function gradeBadge(grade) {
    const map = {
        TruePositive: 'badge badge-true-pos',
        BenignPositive: 'badge badge-benign',
        FalsePositive: 'badge badge-false-pos',
    }
    return <span className={map[grade] || 'badge badge-none'}>{grade || 'Unknown'}</span>
}

function severityBadge(sev) {
    return <span className={`badge badge-${sev.toLowerCase()}`}>{sev}</span>
}

function flagDot(sev) {
    return <span className={`flag-dot ${sev.toLowerCase()}`} title={sev} />
}

export default function Dashboard() {
    const navigate = useNavigate()
    const [stats, setStats] = useState(null)
    const [incidents, setIncidents] = useState([])
    const [meta, setMeta] = useState({ total: 0, page: 1, page_size: 20, total_pages: 1 })
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState(null)

    const [grade, setGrade] = useState('')
    const [flaggedOnly, setFlaggedOnly] = useState(false)
    const [minSuspicion, setMinSuspicion] = useState(0)
    const [page, setPage] = useState(1)

    const lastIncidentFetchRef = useRef(0)

    const fetchStats = useCallback(() => {
        fetch('/stats').then(r => r.json()).then(setStats).catch(() => { })
    }, [])

    useEffect(() => { fetchStats() }, [fetchStats])

    const { latestIncidentUpdate, statsUpdateTrigger } = useWebSocket()

    const fetchIncidents = useCallback(async () => {
        setLoading(true)
        setError(null)
        try {
            const params = new URLSearchParams({
                page,
                page_size: 20,
                flagged_only: flaggedOnly,
                min_suspicion: minSuspicion,
            })
            if (grade) params.append('grade', grade)
            const r = await fetch(`/incidents?${params}`)
            if (!r.ok) throw new Error(`HTTP ${r.status}`)
            const data = await r.json()
            setIncidents(data.incidents)
            setMeta(data.meta)
        } catch {
            setError('Failed to load incidents. Is the API running?')
        } finally {
            setLoading(false)
        }
    }, [grade, flaggedOnly, minSuspicion, page])

    useEffect(() => {
        if (statsUpdateTrigger > 0) {
            fetchStats()
            const now = Date.now()
            if (now - lastIncidentFetchRef.current > 5000) {
                lastIncidentFetchRef.current = now
                fetchIncidents()
            }
        }
    }, [statsUpdateTrigger, fetchStats, fetchIncidents])

    useEffect(() => {
        if (!latestIncidentUpdate) return
        let fi = latestIncidentUpdate
        let inc = fi.incident

        const updatedItem = {
            IncidentId: inc.IncidentId,
            IncidentGrade: inc.IncidentGrade,
            alert_count: inc.alert_count,
            max_suspicion: inc.max_suspicion,
            unique_ip_count: inc.unique_ips.length,
            unique_country_count: inc.unique_countries.length,
            flag_count: fi.flags.length,
            highest_severity: fi.highest_severity || (fi.flags.length ? fi.flags[0].severity : 'NONE'),
            categories: inc.categories,
            mitre_techniques: inc.mitre_techniques,
        }

        setIncidents(prev => {
            const idx = prev.findIndex(item => item.IncidentId === updatedItem.IncidentId)
            let newList = [...prev]
            if (idx >= 0) newList[idx] = updatedItem
            else newList.unshift(updatedItem)
            newList.sort((a, b) => {
                if (b.flag_count !== a.flag_count) return b.flag_count - a.flag_count
                return b.max_suspicion - a.max_suspicion
            })
            return newList
        })
    }, [latestIncidentUpdate])

    useEffect(() => { fetchIncidents() }, [fetchIncidents])
    useEffect(() => { setPage(1) }, [grade, flaggedOnly, minSuspicion])

    return (
        <div className="animate-in">
            <header style={{ marginBottom: '32px' }}>
                <h2 style={{ fontSize: '1.75rem', fontWeight: '700', color: 'var(--text-header)', marginBottom: '8px' }}>
                    Incident Intelligence
                </h2>
                <p style={{ color: 'var(--text-dim)', fontSize: '0.95rem' }}>
                    Real-time correlation and predictive grading of security events.
                </p>
            </header>

            <div className="dashboard-grid">
                <AlertSidebar onSelectIncident={(id) => navigate(`/incident/${id}`)} />

                <div className="dashboard-main" style={{ display: 'flex', flexDirection: 'column', gap: '32px' }}>
                    {/* Stats Overview */}
                    {stats && (
                        <div className="dash-stats">
                            <div className="glass-card stat-item">
                                <span className="stat-label">Total Incidents</span>
                                <span className="stat-val text-gradient">{stats.total_incidents}</span>
                            </div>
                            <div className="glass-card stat-item" style={{ borderLeft: '4px solid var(--critical)' }}>
                                <span className="stat-label">Action Required</span>
                                <span className="stat-val" style={{ color: 'var(--critical)' }}>{stats.flagged_incidents}</span>
                            </div>
                            <div className="glass-card stat-item" style={{ borderLeft: '4px solid var(--low)' }}>
                                <span className="stat-label">True Positives</span>
                                <span className="stat-val" style={{ color: 'var(--low)' }}>{stats.incident_grades?.TruePositive ?? 0}</span>
                            </div>
                        </div>
                    )}

                    {/* Analytics */}
                    <section style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '24px' }}>
                        <div className="glass-card" style={{ padding: '24px' }}>
                            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '20px' }}>
                                <Activity size={18} color="var(--accent)" />
                                <h3 style={{ fontSize: '0.9rem', textTransform: 'uppercase', color: 'var(--text-header)' }}>Alert Velocity</h3>
                            </div>
                            <LiveAlertsChart />
                        </div>
                        <div className="glass-card" style={{ padding: '24px' }}>
                            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '20px' }}>
                                <Shield size={18} color="var(--accent)" />
                                <h3 style={{ fontSize: '0.9rem', textTransform: 'uppercase', color: 'var(--text-header)' }}>Grade Distribution</h3>
                            </div>
                            <ThreatPieChart stats={stats} />
                        </div>
                    </section>

                    {/* Map */}
                    <div className="glass-card" style={{ padding: '24px' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '20px' }}>
                            <Activity size={18} color="var(--accent)" />
                            <h3 style={{ fontSize: '0.9rem', textTransform: 'uppercase', color: 'var(--text-header)' }}>Global Attack Correlation</h3>
                        </div>
                        <AttackMap />
                    </div>

                </div>
            </div>
        </div>
    )
}
