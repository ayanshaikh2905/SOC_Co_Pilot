import React from 'react';

export default function IncidentTimeline({ alerts }) {
    if (!alerts || alerts.length === 0) return null;

    // Assuming alerts are generally ordered by time of occurrence
    // In our synthetic data, they are ordered as generated

    return (
        <div className="card animate-slide-up delay-200" style={{ padding: '16px' }}>
            <h3 style={{ fontSize: '0.85rem', textTransform: 'uppercase', color: 'var(--text-header)', marginBottom: '16px', letterSpacing: '0.05em' }}>
                Event Stream ({alerts.length})
            </h3>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', position: 'relative' }}>
                {/* Vertical line - hidden for extra compactness if preferred, but keeping for now */}
                <div style={{ position: 'absolute', left: '15px', top: 0, bottom: 0, width: '1px', background: 'var(--border)', opacity: 0.5 }}></div>

                {alerts.map((alert, idx) => (
                    <div key={idx} style={{ display: 'flex', gap: '12px', position: 'relative', zIndex: 1 }}>
                        <div style={{
                            width: '28px', height: '28px', borderRadius: '50%',
                            background: alert.SuspicionLevel >= 0.7 ? 'var(--critical)' : alert.SuspicionLevel >= 0.4 ? 'var(--high)' : 'var(--text-dim)',
                            display: 'flex', alignItems: 'center', justifyContent: 'center',
                            flexShrink: 0, border: '3px solid var(--bg-surface)',
                            boxShadow: alert.SuspicionLevel >= 0.7 ? '0 0 8px var(--critical-glow)' : 'none'
                        }}>
                            <span style={{ color: '#fff', fontSize: '10px', fontWeight: 'bold' }}>
                                {alert.SuspicionLevel >= 0.7 ? '!' : '>'}
                            </span>
                        </div>
                        <div style={{ 
                            background: 'rgba(255,255,255,0.02)', 
                            padding: '10px 14px', 
                            borderRadius: '8px', 
                            flex: 1, 
                            border: '1px solid var(--border)',
                            display: 'flex',
                            flexDirection: 'column',
                            gap: '6px'
                        }}>
                            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                                <strong style={{ color: 'var(--text-header)', fontSize: '0.9rem' }}>{alert.AlertTitle}</strong>
                                <span style={{ fontFamily: 'JetBrains Mono', fontSize: '0.7rem', color: alert.SuspicionLevel >= 0.7 ? 'var(--critical)' : 'var(--text-dim)' }}>
                                    SCORE: {((alert.SuspicionLevel || 0) * 100).toFixed(0)}%
                                </span>
                            </div>
                            <div style={{ 
                                fontSize: '0.75rem', 
                                color: 'var(--text-body)', 
                                display: 'grid', 
                                gridTemplateColumns: 'repeat(auto-fit, minmax(140px, 1fr))', 
                                gap: '4px 12px' 
                            }}>
                                <div style={{ whiteSpace: 'nowrap', textOverflow: 'ellipsis', overflow: 'hidden' }}>
                                    <span style={{ color: 'var(--text-dim)', fontSize: '0.7rem' }}>CAT:</span> {alert.Category}
                                </div>
                                <div style={{ whiteSpace: 'nowrap', textOverflow: 'ellipsis', overflow: 'hidden' }}>
                                    <span style={{ color: 'var(--text-dim)', fontSize: '0.7rem' }}>SRC:</span> {alert.IpAddress || 'Internal'}
                                </div>
                                <div style={{ whiteSpace: 'nowrap', textOverflow: 'ellipsis', overflow: 'hidden' }}>
                                    <span style={{ color: 'var(--text-dim)', fontSize: '0.7rem' }}>ACC:</span> {alert.AccountUpn || 'N/A'}
                                </div>
                                <div style={{ whiteSpace: 'nowrap', textOverflow: 'ellipsis', overflow: 'hidden' }}>
                                    <span style={{ color: 'var(--text-dim)', fontSize: '0.7rem' }}>DEV:</span> {alert.DeviceName || 'N/A'}
                                </div>
                            </div>
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
}
