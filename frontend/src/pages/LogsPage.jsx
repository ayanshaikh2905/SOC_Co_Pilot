import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { useWebSocket } from '../hooks/useWebSocket';
import { Database, Search, Filter, Download, Zap } from 'lucide-react';

const LogsPage = () => {
    const navigate = useNavigate();
    const [alerts, setAlerts] = useState([]);
    const [loading, setLoading] = useState(true);
    const [filterText, setFilterText] = useState('');
    const [categoryFilter, setCategoryFilter] = useState('');

    const { latestAlert } = useWebSocket();

    const fetchAlerts = useCallback(async () => {
        try {
            const r = await fetch('/alerts?limit=50&sort=desc');
            const data = await r.json();
            setAlerts(data.alerts || []);
        } catch (err) {
            console.error('Failed to fetch alerts:', err);
        } finally {
            setLoading(false);
        }
    }, []);

    useEffect(() => {
        fetchAlerts();
    }, [fetchAlerts]);

    // Update real-time from WebSocket
    useEffect(() => {
        if (latestAlert) {
            setAlerts(prev => [latestAlert, ...prev].slice(0, 100)); // Keep last 100
        }
    }, [latestAlert]);

    const filteredAlerts = (alerts || []).filter(a => {
        const title = a?.AlertTitle || '';
        const ip = a?.IpAddress || '';
        const cat = a?.Category || '';
        const matchesSearch = (title + ip + cat).toLowerCase().includes(filterText.toLowerCase());
        const matchesCat = categoryFilter ? cat === categoryFilter : true;
        return matchesSearch && matchesCat;
    });

    const categories = Array.from(new Set((alerts || []).map(a => a?.Category).filter(Boolean)));

    return (
        <div className="animate-in">
            <header style={{ marginBottom: '32px', display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end' }}>
                <div>
                    <h2 style={{ fontSize: '1.75rem', fontWeight: '700', color: 'var(--text-header)', marginBottom: '8px' }}>
                        Raw Ingestion Streams
                    </h2>
                    <p style={{ color: 'var(--text-dim)', fontSize: '0.95rem' }}>
                        Real-time monitoring of all incoming security alerts from global nodes.
                    </p>
                </div>
                <div style={{ display: 'flex', gap: '12px' }}>
                    <button className="glass-card" style={{ padding: '10px 16px', display: 'flex', alignItems: 'center', gap: '8px', cursor: 'pointer', fontSize: '0.85rem' }}>
                        <Download size={16} /> Export CSV
                    </button>
                    <button onClick={fetchAlerts} className="glass-card" style={{ padding: '10px 16px', border: '1px solid var(--accent)', color: 'var(--accent)', cursor: 'pointer', fontSize: '0.85rem' }}>
                        Refresh Stream
                    </button>
                </div>
            </header>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 300px', gap: '24px' }}>
                <div className="data-table-container glass-panel">
                    <table className="data-table">
                        <thead>
                            <tr>
                                <th>Timestamp</th>
                                <th>Alert Title</th>
                                <th>Category</th>
                                <th>IP Address</th>
                                <th>MITRE</th>
                                <th>Suspicion</th>
                            </tr>
                        </thead>
                        <tbody>
                            {filteredAlerts.length > 0 ? (
                                filteredAlerts.map((a, i) => (
                                    <tr 
                                      key={i} 
                                      onClick={() => a.IncidentId && navigate(`/incident/${a.IncidentId}`)}
                                      className="interactive-row"
                                      style={{ cursor: a.IncidentId ? 'pointer' : 'default' }}
                                    >
                                        <td style={{ fontFamily: 'JetBrains Mono', color: 'var(--text-dim)', fontSize: '0.75rem' }}>
                                            {new Date().toLocaleTimeString()}
                                        </td>
                                        <td style={{ fontWeight: '600', color: 'var(--text-header)' }}>{a.AlertTitle}</td>
                                        <td><span className="badge badge-low" style={{ background: 'rgba(255,255,255,0.05)', color: 'var(--text-body)' }}>{a.Category}</span></td>
                                        <td style={{ fontFamily: 'JetBrains Mono', fontSize: '0.8rem' }}>{a.IpAddress || 'Internal'}</td>
                                        <td>
                                            <span style={{ fontSize: '0.7rem', color: 'var(--accent)', background: 'rgba(56, 189, 248, 0.1)', padding: '2px 6px', borderRadius: '4px' }}>
                                                {a.MitreTechniques || 'N/A'}
                                            </span>
                                        </td>
                                        <td>
                                            <span style={{ fontWeight: '700', color: (a.SuspicionLevel || 0) > 0.7 ? 'var(--critical)' : (a.SuspicionLevel || 0) > 0.4 ? 'var(--high)' : 'var(--low)' }}>
                                                {((a.SuspicionLevel || 0) * 100).toFixed(0)}%
                                            </span>
                                        </td>
                                    </tr>
                                ))
                            ) : (
                                <tr>
                                    <td colSpan="6" style={{ textAlign: 'center', padding: '40px', color: 'var(--text-dim)' }}>
                                        No logs matching the current view criteria.
                                    </td>
                                </tr>
                            )}
                        </tbody>
                    </table>
                </div>

                <aside style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
                    <div className="glass-card" style={{ padding: '24px' }}>
                        <h4 style={{ fontSize: '0.85rem', textTransform: 'uppercase', marginBottom: '16px', color: 'var(--text-header)' }}>Refine Stream</h4>
                        
                        <div style={{ marginBottom: '16px' }}>
                            <label style={{ fontSize: '0.7rem', textTransform: 'uppercase', color: 'var(--text-dim)', marginBottom: '8px', display: 'block' }}>Search Feed</label>
                            <div style={{ position: 'relative' }}>
                                <Search size={14} style={{ position: 'absolute', left: '12px', top: '12px', color: 'var(--text-dim)' }} />
                                <input 
                                    type="text" 
                                    placeholder="Filter by IP, Title..." 
                                    style={{ width: '100%', padding: '8px 12px 8px 36px', background: 'var(--bg-deep)', border: '1px solid var(--border)', borderRadius: '8px', color: 'white', fontSize: '0.85rem' }}
                                    value={filterText}
                                    onChange={e => setFilterText(e.target.value)}
                                />
                            </div>
                        </div>

                        <div style={{ marginBottom: '16px' }}>
                            <label style={{ fontSize: '0.7rem', textTransform: 'uppercase', color: 'var(--text-dim)', marginBottom: '8px', display: 'block' }}>Category Isolation</label>
                            <select 
                                value={categoryFilter}
                                onChange={e => setCategoryFilter(e.target.value)}
                                style={{ width: '100%', padding: '8px 12px', background: 'var(--bg-deep)', border: '1px solid var(--border)', borderRadius: '8px', color: 'white', fontSize: '0.85rem' }}
                            >
                                <option value="">Global Overview</option>
                                {categories.map(c => <option key={c} value={c}>{c}</option>)}
                            </select>
                        </div>
                    </div>
                </aside>
            </div>
        </div>
    );
};

export default LogsPage;
