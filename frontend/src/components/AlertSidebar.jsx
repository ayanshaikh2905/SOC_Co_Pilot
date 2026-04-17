import { useState, useEffect, useRef } from 'react';
import { useWebSocket } from '../hooks/useWebSocket';

// Only show alerts with suspicion >= 0.65 (HIGH/CRITICAL range)
const CRITICAL_THRESHOLD = 0.65;
const MAX_ALERTS = 30;

function getSeverityLabel(suspicion) {
    if (suspicion >= 0.85) return 'CRITICAL';
    if (suspicion >= 0.65) return 'HIGH';
    return null; // filtered out
}

function getSeverityClass(suspicion) {
    if (suspicion >= 0.85) return 'critical';
    return 'high';
}

// Pulse animation key for new items
let _key = 0;

export default function AlertSidebar({ onSelectIncident }) {
    const { latestAlert } = useWebSocket();
    const [alerts, setAlerts] = useState([]);
    const listRef = useRef(null);

    useEffect(() => {
        if (!latestAlert) return;
        // Only keep alerts above the critical threshold
        if ((latestAlert.SuspicionLevel ?? 0) < CRITICAL_THRESHOLD) return;

        setAlerts(prev => {
            const entry = { ...latestAlert, _key: _key++ };
            const next = [entry, ...prev];
            if (next.length > MAX_ALERTS) next.length = MAX_ALERTS;
            return next;
        });
    }, [latestAlert]);

    return (
        <div className="alert-sidebar card">
            <div className="sidebar-header">
                <span className="sidebar-title">
                    <span className="sidebar-pulse-dot" />
                    Critical Alerts
                </span>
                <span className="sidebar-count">{alerts.length}</span>
            </div>

            <div className="alert-list" ref={listRef}>
                {alerts.length === 0 && (
                    <div className="sidebar-waiting">
                        <span className="sidebar-waiting-icon">🛡</span>
                        <span>Monitoring for critical events…</span>
                    </div>
                )}
                {alerts.map((alert) => {
                    const sev = getSeverityLabel(alert.SuspicionLevel);
                    const sevClass = getSeverityClass(alert.SuspicionLevel);
                    return (
                        <div
                            key={alert._key}
                            className={`alert-stream-item alert-stream-item--${sevClass} animate-slide-left`}
                            onClick={() => onSelectIncident && onSelectIncident(alert.IncidentId)}
                            title={`Click to investigate Incident #${alert.IncidentId}`}
                        >
                            <div className="alert-stream-header">
                                <span className={`alert-stream-badge badge-${sevClass}`}>
                                    {sev}
                                </span>
                                <span className="alert-stream-time">Inc #{alert.IncidentId}</span>
                            </div>
                            <div className="alert-stream-title">{alert.AlertTitle}</div>
                            <div className="alert-stream-meta">
                                <span className="meta-label">User</span>
                                <span className="meta-value">{alert.AccountUpn || 'Unknown'}</span>
                            </div>
                            <div className="alert-stream-meta">
                                <span className="meta-label">IP</span>
                                <span className="meta-value mono">{alert.IpAddress || '—'}</span>
                                <span className="meta-country">({alert.CountryCode || '??'})</span>
                            </div>
                            <div className="alert-stream-cta">
                                Investigate → AI Summary &amp; Co-Pilot
                            </div>
                        </div>
                    );
                })}
            </div>
        </div>
    );
}
