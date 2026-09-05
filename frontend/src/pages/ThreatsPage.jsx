import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Shield, Globe, Terminal, AlertTriangle, Search, ExternalLink, RefreshCw, CheckCircle, Database } from 'lucide-react';

const ThreatsPage = () => {
    const [liveIocs, setLiveIocs] = useState([]);
    const [cisaVulns, setCisaVulns] = useState([]);
    const [loadingIocs, setLoadingIocs] = useState(true);
    const [loadingCisa, setLoadingCisa] = useState(true);
    
    // IP Lookup state
    const [searchIp, setSearchIp] = useState('185.220.101.5');
    const [lookupResult, setLookupResult] = useState(null);
    const [searching, setSearching] = useState(false);

    useEffect(() => {
        fetchLiveIocs();
        fetchCisaKev();
    }, []);

    const fetchLiveIocs = async () => {
        setLoadingIocs(true);
        try {
            const res = await fetch('/threat-intel/live-iocs?limit=15');
            if (res.ok) {
                const data = await res.json();
                setLiveIocs(data.iocs || []);
            }
        } catch (err) {
            console.error('Failed to load ThreatFox IOCs:', err);
        } finally {
            setLoadingIocs(false);
        }
    };

    const fetchCisaKev = async () => {
        setLoadingCisa(true);
        try {
            const res = await fetch('/threat-intel/cisa-kev?limit=10');
            if (res.ok) {
                const data = await res.json();
                setCisaVulns(data.vulnerabilities || []);
            }
        } catch (err) {
            console.error('Failed to load CISA KEV catalog:', err);
        } finally {
            setLoadingCisa(false);
        }
    };

    const handleIpSearch = async (e) => {
        e.preventDefault();
        if (!searchIp.trim()) return;
        setSearching(true);
        try {
            const res = await fetch(`/threat-intel/lookup/${encodeURIComponent(searchIp.trim())}`);
            if (res.ok) {
                const data = await res.json();
                setLookupResult(data);
            }
        } catch (err) {
            console.error('Failed to search IP reputation:', err);
        } finally {
            setSearching(false);
        }
    };

    return (
        <div className="animate-in" style={{ paddingBottom: '40px' }}>
            <header style={{ marginBottom: '32px' }}>
                <h2 style={{ fontSize: '1.75rem', fontWeight: '700', color: 'var(--text-header)', marginBottom: '8px', display: 'flex', alignItems: 'center', gap: '12px' }}>
                    <Shield color="var(--accent)" size={28} /> Real Cybersecurity Threat Intelligence
                </h2>
                <p style={{ color: 'var(--text-dim)', fontSize: '0.95rem' }}>
                    Synchronized live feeds from <strong>Abuse.ch ThreatFox</strong>, <strong>US CISA Known Exploited Vulnerabilities</strong>, and live ASN/IP Geolocation lookup.
                </p>
            </header>

            {/* IP Reputation Lookup Tool */}
            <div className="glass-card" style={{ padding: '24px', marginBottom: '28px', border: '1px solid var(--border-bright)' }}>
                <h3 style={{ fontSize: '1rem', fontWeight: '700', color: 'var(--text-header)', marginBottom: '14px', display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <Search size={18} color="var(--accent)" /> Real-Time IP Threat Reputation Lookup
                </h3>
                <form onSubmit={handleIpSearch} style={{ display: 'flex', gap: '12px', marginBottom: '20px' }}>
                    <input
                        type="text"
                        value={searchIp}
                        onChange={(e) => setSearchIp(e.target.value)}
                        placeholder="Enter IP address (e.g., 185.220.101.5)..."
                        style={{
                            flex: 1,
                            padding: '12px 16px',
                            background: 'rgba(0,0,0,0.3)',
                            border: '1px solid var(--border)',
                            borderRadius: '8px',
                            color: '#fff',
                            fontFamily: 'JetBrains Mono',
                            fontSize: '0.9rem',
                        }}
                    />
                    <button
                        type="submit"
                        disabled={searching}
                        style={{
                            padding: '12px 24px',
                            background: 'var(--accent)',
                            color: '#fff',
                            border: 'none',
                            borderRadius: '8px',
                            fontWeight: '600',
                            cursor: 'pointer',
                            display: 'flex',
                            alignItems: 'center',
                            gap: '8px',
                        }}
                    >
                        {searching ? <RefreshCw size={16} className="spin" /> : <Search size={16} />}
                        Analyze IP
                    </button>
                </form>

                {lookupResult && (
                    <div style={{ padding: '18px', background: 'rgba(255,255,255,0.02)', borderRadius: '10px', border: '1px solid var(--border)' }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
                            <span style={{ fontSize: '1.2rem', fontWeight: '700', fontFamily: 'JetBrains Mono', color: 'var(--accent)' }}>
                                {lookupResult.ip}
                            </span>
                            <span className={`badge badge-${lookupResult.is_malicious ? 'high' : 'low'}`} style={{ padding: '6px 14px', fontSize: '0.85rem' }}>
                                {lookupResult.is_malicious ? 'MALICIOUS / HIGH RISK' : 'CLEAN / LOW RISK'}
                            </span>
                        </div>
                        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '16px', fontSize: '0.85rem' }}>
                            <div>
                                <span style={{ color: 'var(--text-dim)', display: 'block', fontSize: '0.75rem' }}>VIRUSTOTAL DETECTIONS</span>
                                <strong style={{ color: (lookupResult.virustotal_detections || 0) > 0 ? 'var(--critical)' : 'var(--low)', fontSize: '1rem' }}>
                                    {lookupResult.virustotal_detections !== undefined ? `${lookupResult.virustotal_detections} / ${lookupResult.virustotal_total || 90} engines` : 'No Detections'}
                                </strong>
                            </div>
                            <div>
                                <span style={{ color: 'var(--text-dim)', display: 'block', fontSize: '0.75rem' }}>ABUSEIPDB SCORE</span>
                                <strong style={{ color: (lookupResult.abuse_confidence_score || 0) > 50 ? 'var(--critical)' : 'var(--low)', fontSize: '1rem' }}>
                                    {lookupResult.abuse_confidence_score || 0}% {lookupResult.total_reports ? `(${lookupResult.total_reports} reports)` : ''}
                                </strong>
                            </div>
                            <div>
                                <span style={{ color: 'var(--text-dim)', display: 'block', fontSize: '0.75rem' }}>ISP / NETWORK</span>
                                <strong style={{ color: '#fff' }}>{lookupResult.isp || 'N/A'}</strong>
                            </div>
                            <div>
                                <span style={{ color: 'var(--text-dim)', display: 'block', fontSize: '0.75rem' }}>COUNTRY / TYPE</span>
                                <strong style={{ color: '#fff' }}>{lookupResult.country_code || 'US'} ({lookupResult.usage_type || 'General'})</strong>
                            </div>
                        </div>

                        {lookupResult.malware_families && lookupResult.malware_families.length > 0 && (
                            <div style={{ marginTop: '14px', paddingTop: '12px', borderTop: '1px dashed var(--border)' }}>
                                <span style={{ color: 'var(--text-dim)', fontSize: '0.8rem' }}>ThreatFox Malware Associations: </span>
                                {lookupResult.malware_families.map((m, idx) => (
                                    <span key={idx} style={{ padding: '2px 8px', background: 'rgba(239, 68, 68, 0.2)', color: 'var(--critical)', borderRadius: '4px', fontSize: '0.75rem', marginRight: '6px' }}>
                                        {m}
                                    </span>
                                ))}
                            </div>
                        )}
                    </div>
                )}
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '24px' }}>
                {/* Abuse.ch ThreatFox Live Feed */}
                <div className="glass-card" style={{ padding: '24px' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                            <Globe size={18} color="var(--accent)" />
                            <h3 style={{ fontSize: '0.95rem', textTransform: 'uppercase', fontWeight: '700', color: 'var(--text-header)' }}>
                                Abuse.ch ThreatFox (Live Malware IOCs)
                            </h3>
                        </div>
                        <button onClick={fetchLiveIocs} style={{ background: 'none', border: 'none', color: 'var(--accent)', cursor: 'pointer' }}>
                            <RefreshCw size={14} className={loadingIocs ? 'spin' : ''} />
                        </button>
                    </div>

                    {loadingIocs ? (
                        <p style={{ color: 'var(--text-dim)', fontSize: '0.85rem' }}>Loading live threat indicators...</p>
                    ) : (
                        <div className="data-table-container" style={{ maxHeight: '420px', overflowY: 'auto' }}>
                            <table className="data-table">
                                <thead>
                                    <tr>
                                        <th>IOC Target</th>
                                        <th>Threat Type</th>
                                        <th>Malware</th>
                                        <th>Confidence</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {liveIocs.map((item, i) => (
                                        <tr key={i}>
                                            <td style={{ fontFamily: 'JetBrains Mono', fontSize: '0.75rem', color: 'var(--accent)' }}>
                                                {item.ioc}
                                            </td>
                                            <td style={{ fontSize: '0.75rem' }}>{item.threat_type_printable || item.threat_type}</td>
                                            <td style={{ fontWeight: '600', color: 'var(--text-header)', fontSize: '0.8rem' }}>
                                                {item.malware_printable || item.malware || 'Unknown'}
                                            </td>
                                            <td>
                                                <span className="badge badge-high" style={{ fontSize: '0.7rem' }}>
                                                    {item.confidence_level}%
                                                </span>
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    )}
                </div>

                {/* CISA Known Exploited Vulnerabilities Feed */}
                <div className="glass-card" style={{ padding: '24px' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                            <Database size={18} color="var(--critical)" />
                            <h3 style={{ fontSize: '0.95rem', textTransform: 'uppercase', fontWeight: '700', color: 'var(--text-header)' }}>
                                CISA Known Exploited Vulnerabilities
                            </h3>
                        </div>
                        <button onClick={fetchCisaKev} style={{ background: 'none', border: 'none', color: 'var(--accent)', cursor: 'pointer' }}>
                            <RefreshCw size={14} className={loadingCisa ? 'spin' : ''} />
                        </button>
                    </div>

                    {loadingCisa ? (
                        <p style={{ color: 'var(--text-dim)', fontSize: '0.85rem' }}>Loading CISA vulnerability feed...</p>
                    ) : (
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', maxHeight: '420px', overflowY: 'auto' }}>
                            {cisaVulns.map((v, i) => (
                                <div key={i} style={{ padding: '14px', background: 'rgba(255,255,255,0.02)', borderRadius: '8px', border: '1px solid var(--border)' }}>
                                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '4px' }}>
                                        <span style={{ fontFamily: 'JetBrains Mono', fontSize: '0.85rem', fontWeight: '700', color: 'var(--critical)' }}>
                                            {v.cveID}
                                        </span>
                                        <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)' }}>
                                            Added: {v.dateAdded}
                                        </span>
                                    </div>
                                    <div style={{ fontSize: '0.85rem', fontWeight: '600', color: 'var(--text-header)', marginBottom: '4px' }}>
                                        {v.vendorProject} - {v.product} ({v.vulnerabilityName})
                                    </div>
                                    <div style={{ fontSize: '0.75rem', color: 'var(--text-dim)', lineHeight: '1.4' }}>
                                        {v.shortDescription?.slice(0, 120)}...
                                    </div>
                                </div>
                            ))}
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
};

export default ThreatsPage;
