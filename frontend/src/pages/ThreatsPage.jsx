import React from 'react';
import { motion } from 'framer-motion';
import { Shield, Globe, Terminal, AlertTriangle, ExternalLink, Zap } from 'lucide-react';

const ThreatsPage = () => {
    const feeds = [
        { name: 'Emerging Threats', status: 'Active', source: 'Proofpoint', latency: '12ms' },
        { name: 'Abuse.ch URLHaus', status: 'Active', source: 'OpenSource', latency: '45ms' },
        { name: 'Spamhaus DROP', status: 'Degraded', source: 'Commercial', latency: '120ms' },
        { name: 'AlienVault OTX', status: 'Active', source: 'AT&T', latency: '34ms' },
    ];

    const techniques = [
        { id: 'T1566', name: 'Phishing', count: 124, trend: '+12%' },
        { id: 'T1059', name: 'Command & Scripting Interpreter', count: 89, trend: '-5%' },
        { id: 'T1078', name: 'Valid Accounts', count: 56, trend: '+8%' },
    ];

    return (
        <div className="animate-in">
            <header style={{ marginBottom: '32px' }}>
                <h2 style={{ fontSize: '1.75rem', fontWeight: '700', color: 'var(--text-header)', marginBottom: '8px' }}>
                    Threat Intelligence Center
                </h2>
                <p style={{ color: 'var(--text-dim)', fontSize: '0.95rem' }}>
                    Global adversary mapping and real-time feed synchronization.
                </p>
            </header>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 350px', gap: '24px' }}>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
                    {/* Active Feed Status */}
                    <div className="glass-card" style={{ padding: '24px' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '20px' }}>
                            <Globe size={18} color="var(--accent)" />
                            <h3 style={{ fontSize: '0.9rem', textTransform: 'uppercase', color: 'var(--text-header)' }}>Ingestion Pipeline</h3>
                        </div>
                        
                        <div className="data-table-container">
                            <table className="data-table">
                                <thead>
                                    <tr>
                                        <th>Feed Name</th>
                                        <th>Source</th>
                                        <th>Latency</th>
                                        <th>Status</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {feeds.map((f, i) => (
                                        <tr key={i}>
                                            <td style={{ fontWeight: '500', color: 'var(--text-header)' }}>{f.name}</td>
                                            <td>{f.source}</td>
                                            <td style={{ fontFamily: 'JetBrains Mono', fontSize: '0.75rem' }}>{f.latency}</td>
                                            <td>
                                                <span className={`badge badge-${f.status === 'Active' ? 'low' : 'medium'}`}>
                                                    {f.status}
                                                </span>
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    </div>

                    {/* MITRE Mapping */}
                    <div className="glass-card" style={{ padding: '24px' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '20px' }}>
                            <Terminal size={18} color="var(--accent)" />
                            <h3 style={{ fontSize: '0.9rem', textTransform: 'uppercase', color: 'var(--text-header)' }}>Trending Adversary Techniques</h3>
                        </div>
                        
                        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '16px' }}>
                            {techniques.map((t, i) => (
                                <div key={i} style={{ padding: '16px', background: 'rgba(255,255,255,0.03)', borderRadius: '8px', border: '1px solid var(--border)' }}>
                                    <div style={{ fontSize: '0.65rem', color: 'var(--accent)', fontFamily: 'JetBrains Mono', marginBottom: '4px' }}>{t.id}</div>
                                    <div style={{ fontSize: '0.95rem', fontWeight: '700', color: 'var(--text-header)', marginBottom: '8px' }}>{t.name}</div>
                                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                        <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)' }}>{t.count} hits</span>
                                        <span style={{ fontSize: '0.75rem', color: t.trend.startsWith('+') ? 'var(--critical)' : 'var(--low)' }}>{t.trend}</span>
                                    </div>
                                </div>
                            ))}
                        </div>
                        
                        <button style={{ marginTop: '20px', background: 'none', border: 'none', color: 'var(--accent)', fontSize: '0.8rem', display: 'flex', alignItems: 'center', gap: '4px', cursor: 'pointer' }}>
                            View full MITRE Matrix <ExternalLink size={12} />
                        </button>
                    </div>
                </div>

                <aside style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
                    <div className="glass-card" style={{ padding: '24px', border: '1px solid var(--border-bright)' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '16px', color: 'var(--accent)' }}>
                            <AlertTriangle size={18} />
                            <h3 style={{ fontSize: '0.9rem', textTransform: 'uppercase', color: 'var(--text-header)' }}>Global Alert</h3>
                        </div>
                        <p style={{ fontSize: '0.85rem', color: 'var(--text-body)', lineHeight: '1.6', marginBottom: '16px' }}>
                            New ransomware variant "CyberPulse" detected in 14 global regions. Automated blocklists have been updated.
                        </p>
                        <div style={{ padding: '12px', background: 'rgba(239, 68, 68, 0.1)', borderRadius: '8px', border: '1px solid rgba(239, 68, 68, 0.2)', color: 'var(--critical)', fontSize: '0.8rem', fontWeight: '600' }}>
                            IOC Bloom: 4,321 IPs Blacklisted
                        </div>
                    </div>

                </aside>
            </div>
        </div>
    );
};

export default ThreatsPage;
