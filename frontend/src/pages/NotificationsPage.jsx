import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  Bell, CheckCheck, ShieldAlert, Zap, Filter, Search, Download, Trash2,
  CheckCircle2, AlertTriangle, Radio, Server, MessageSquare, ArrowUpRight 
} from 'lucide-react';
import { useWebSocket } from '../hooks/useWebSocket';

export default function NotificationsPage() {
  const navigate = useNavigate();
  const { 
    notifications, 
    unreadCount, 
    notificationStats: stats, 
    markAsRead, 
    markAllAsRead, 
    deleteNotification, 
    clearAllNotifications 
  } = useWebSocket();

  const [activeTab, setActiveTab] = useState('all'); // 'all' | 'critical' | 'soar' | 'unread'
  const [searchTerm, setSearchTerm] = useState('');

  const exportCSV = () => {
    if (notifications.length === 0) return;
    let csv = "NotificationID,Timestamp,IncidentID,Severity,Priority,Title,Playbook,TargetAsset,ReadStatus\n";
    notifications.forEach(n => {
      csv += `"${n.id}","${n.timestamp}","${n.incident_id}","${n.severity}","${n.priority}","${n.title.replace(/"/g, '""')}","${n.playbook_name || ''}","${n.target_asset.replace(/"/g, '""')}","${n.read ? 'READ' : 'UNREAD'}"\n`;
    });

    const blob = new Blob([csv], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `SOC_Notifications_Audit_${new Date().toISOString().slice(0, 10)}.csv`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
  };

  const filteredNotifs = notifications.filter(n => {
    if (activeTab === 'critical' && n.severity !== 'CRITICAL' && n.priority !== 'P1') return false;
    if (activeTab === 'soar' && !n.playbook_name) return false;
    if (activeTab === 'unread' && n.read) return false;

    if (searchTerm) {
      const s = searchTerm.toLowerCase();
      return (
        n.title.toLowerCase().includes(s) ||
        (n.playbook_name && n.playbook_name.toLowerCase().includes(s)) ||
        (n.target_asset && n.target_asset.toLowerCase().includes(s)) ||
        String(n.incident_id).includes(s)
      );
    }
    return true;
  });

  return (
    <div style={{ paddingBottom: '60px' }}>
      {/* Header */}
      <header style={{ marginBottom: '32px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
              <div style={{ padding: '8px', background: 'rgba(56, 189, 248, 0.1)', borderRadius: '10px', display: 'flex' }}>
                <Bell size={24} color="var(--accent)" />
              </div>
              <h2 style={{ fontSize: '2.2rem', fontWeight: '800', color: 'var(--text-header)', letterSpacing: '-0.02em', display: 'flex', alignItems: 'center', gap: '12px' }}>
                SOC Notifications & <span style={{ color: 'var(--accent)' }}>SOAR Audit</span>
                <span style={{ 
                  display: 'inline-flex', 
                  alignItems: 'center', 
                  gap: '6px', 
                  fontSize: '0.75rem', 
                  fontWeight: 700, 
                  background: 'rgba(34, 197, 94, 0.15)', 
                  color: '#22c55e', 
                  padding: '4px 10px', 
                  borderRadius: '20px',
                  border: '1px solid rgba(34, 197, 94, 0.3)'
                }}>
                  <Radio size={12} className="pulse-icon" /> Streaming Live
                </span>
              </h2>
            </div>
            <p style={{ color: 'var(--text-dim)', fontSize: '1rem', marginTop: '6px' }}>
              Industry-grade real-time audit feed of automated SOAR containment dispatches & high-priority incident notifications.
            </p>
          </div>

          <div style={{ display: 'flex', gap: '10px' }}>
            {unreadCount > 0 && (
              <button
                onClick={markAllAsRead}
                className="btn-secondary"
                style={{ fontSize: '0.85rem', padding: '9px 16px', display: 'flex', alignItems: 'center', gap: '6px' }}
              >
                <CheckCheck size={16} color="#22c55e" /> Mark All Read ({unreadCount})
              </button>
            )}

            {notifications.length > 0 && (
              <button
                onClick={clearAllNotifications}
                className="btn-secondary"
                style={{ fontSize: '0.85rem', padding: '9px 16px', display: 'flex', alignItems: 'center', gap: '6px', color: '#ef4444', borderColor: 'rgba(239, 68, 68, 0.3)' }}
              >
                <Trash2 size={16} /> Clear Audit Feed
              </button>
            )}

            <button
              onClick={exportCSV}
              className="btn-primary"
              style={{ fontSize: '0.85rem', padding: '9px 18px', display: 'flex', alignItems: 'center', gap: '6px' }}
            >
              <Download size={16} /> Export Audit Log (.csv)
            </button>
          </div>
        </div>

        {/* Metrics Grid */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '16px' }}>
          <div className="glass-card" style={{ padding: '20px', background: 'rgba(255,255,255,0.02)' }}>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-dim)', textTransform: 'uppercase', fontWeight: 700, letterSpacing: '0.08em', marginBottom: '8px' }}>
              Total Notifications
            </div>
            <div style={{ fontSize: '2rem', fontWeight: 900, color: 'var(--text-header)' }}>
              {stats.total || notifications.length}
            </div>
          </div>

          <div className="glass-card" style={{ padding: '20px', background: 'rgba(239, 68, 68, 0.05)', border: '1px solid rgba(239, 68, 68, 0.3)' }}>
            <div style={{ fontSize: '0.75rem', color: 'var(--critical)', textTransform: 'uppercase', fontWeight: 700, letterSpacing: '0.08em', marginBottom: '8px' }}>
              Unread Alerts
            </div>
            <div style={{ fontSize: '2rem', fontWeight: 900, color: 'var(--critical)' }}>
              {unreadCount}
            </div>
          </div>

          <div className="glass-card" style={{ padding: '20px', background: 'rgba(249, 115, 22, 0.05)', border: '1px solid rgba(249, 115, 22, 0.3)' }}>
            <div style={{ fontSize: '0.75rem', color: 'var(--high)', textTransform: 'uppercase', fontWeight: 700, letterSpacing: '0.08em', marginBottom: '8px' }}>
              Critical P1 Dispatches
            </div>
            <div style={{ fontSize: '2rem', fontWeight: 900, color: 'var(--high)' }}>
              {stats.p1_count}
            </div>
          </div>

          <div className="glass-card" style={{ padding: '20px', background: 'rgba(56, 189, 248, 0.05)', border: '1px solid var(--border-bright)' }}>
            <div style={{ fontSize: '0.75rem', color: 'var(--accent)', textTransform: 'uppercase', fontWeight: 700, letterSpacing: '0.08em', marginBottom: '8px' }}>
              Dispatched Channels
            </div>
            <div style={{ fontSize: '1.15rem', fontWeight: 800, color: 'var(--text-header)', marginTop: '4px' }}>
              Slack • PagerDuty • ServiceNow
            </div>
          </div>
        </div>
      </header>

      {/* Controls Bar */}
      <div className="glass-card" style={{ padding: '16px 20px', marginBottom: '24px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        {/* Tabs */}
        <div style={{ display: 'flex', gap: '8px' }}>
          {[
            { id: 'all', label: `All (${notifications.length})` },
            { id: 'unread', label: `Unread (${unreadCount})` },
            { id: 'critical', label: `Critical / P1 (${stats.p1_count})` },
            { id: 'soar', label: 'Automated SOAR Actions' }
          ].map(t => (
            <button
              key={t.id}
              onClick={() => setActiveTab(t.id)}
              style={{
                background: activeTab === t.id ? 'rgba(56, 189, 248, 0.15)' : 'transparent',
                color: activeTab === t.id ? 'var(--accent)' : 'var(--text-dim)',
                border: activeTab === t.id ? '1px solid var(--border-bright)' : '1px solid transparent',
                padding: '8px 16px',
                borderRadius: '8px',
                cursor: 'pointer',
                fontSize: '0.85rem',
                fontWeight: 600,
                transition: 'all 0.2s'
              }}
            >
              {t.label}
            </button>
          ))}
        </div>

        {/* Search Input */}
        <div style={{ position: 'relative', width: '320px' }}>
          <Search size={16} color="var(--text-dim)" style={{ position: 'absolute', left: '12px', top: '50%', transform: 'translateY(-50%)' }} />
          <input
            type="text"
            placeholder="Search incident, IP, user, or playbook..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            style={{
              width: '100%',
              padding: '8px 12px 8px 36px',
              background: 'rgba(0,0,0,0.3)',
              border: '1px solid var(--border)',
              borderRadius: '8px',
              color: 'var(--text-header)',
              fontSize: '0.85rem',
              outline: 'none'
            }}
          />
        </div>
      </div>

      {/* Notifications List */}
      {filteredNotifs.length === 0 ? (
        <div className="glass-card" style={{ padding: '50px', textAlign: 'center', color: 'var(--text-dim)' }}>
          <Bell size={36} style={{ opacity: 0.4, marginBottom: '12px' }} />
          <div style={{ fontSize: '1.1rem', fontWeight: 600, color: 'var(--text-header)' }}>No notifications match your current filter.</div>
          <div style={{ fontSize: '0.85rem', marginTop: '6px' }}>New alerts and automated SOAR actions will stream here automatically.</div>
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          {filteredNotifs.map((n) => (
            <div
              key={n.id}
              className="glass-card animate-in"
              style={{
                padding: '20px 24px',
                borderLeft: `4px solid ${severityColor(n.severity)}`,
                background: n.read ? 'rgba(255,255,255,0.015)' : 'rgba(56, 189, 248, 0.04)',
                transition: 'all 0.2s',
                display: 'flex',
                flexDirection: 'column',
                gap: '14px',
                position: 'relative'
              }}
            >
              {/* Header Row */}
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                  <span className={`badge badge-${n.severity.toLowerCase()}`} style={{ padding: '4px 10px', fontSize: '0.75rem', fontWeight: 800 }}>
                    {n.severity}
                  </span>
                  <span style={{ 
                    fontSize: '0.75rem', 
                    fontWeight: 800, 
                    color: n.priority === 'P1' ? 'var(--critical)' : 'var(--accent)',
                    background: 'rgba(255,255,255,0.05)',
                    padding: '3px 8px',
                    borderRadius: '4px'
                  }}>
                    {n.priority}
                  </span>
                  <span style={{ fontSize: '0.8rem', color: 'var(--text-dim)', fontFamily: 'JetBrains Mono' }}>
                    {n.timestamp}
                  </span>
                  {!n.read && (
                    <span style={{ background: '#ef4444', width: '8px', height: '8px', borderRadius: '50%', boxShadow: '0 0 6px #ef4444' }} title="Unread" />
                  )}
                </div>

                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  {!n.read && (
                    <button
                      onClick={() => markAsRead([n.id])}
                      style={{
                        background: 'none',
                        border: '1px solid var(--border)',
                        color: 'var(--text-dim)',
                        padding: '6px 10px',
                        borderRadius: '6px',
                        fontSize: '0.75rem',
                        fontWeight: 600,
                        cursor: 'pointer'
                      }}
                      title="Mark Read"
                    >
                      Mark Read
                    </button>
                  )}

                  <button
                    onClick={() => deleteNotification(n.id)}
                    style={{
                      background: 'none',
                      border: '1px solid var(--border)',
                      color: '#ef4444',
                      padding: '6px',
                      borderRadius: '6px',
                      cursor: 'pointer',
                      display: 'flex',
                      alignItems: 'center'
                    }}
                    title="Delete Notification"
                  >
                    <Trash2 size={14} />
                  </button>

                  <button
                    onClick={() => navigate(`/incident/${n.incident_id}`)}
                    style={{
                      background: 'none',
                      border: '1px solid var(--border)',
                      color: 'var(--accent)',
                      padding: '6px 12px',
                      borderRadius: '6px',
                      fontSize: '0.8rem',
                      fontWeight: 600,
                      cursor: 'pointer',
                      display: 'flex',
                      alignItems: 'center',
                      gap: '6px',
                      transition: 'all 0.2s'
                    }}
                    onMouseEnter={(e) => e.currentTarget.style.borderColor = 'var(--accent)'}
                    onMouseLeave={(e) => e.currentTarget.style.borderColor = 'var(--border)'}
                  >
                    <span>Investigate Incident #{n.incident_id}</span>
                    <ArrowUpRight size={14} />
                  </button>
                </div>
              </div>

              {/* Title & Target */}
              <div>
                <h4 style={{ fontSize: '1.05rem', fontWeight: 700, color: 'var(--text-header)', marginBottom: '6px' }}>
                  {n.title}
                </h4>
                <div style={{ fontSize: '0.85rem', color: 'var(--text-dim)', display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <span style={{ fontWeight: 600, color: 'var(--text-body)' }}>Target Entity:</span>
                  <span style={{ fontFamily: 'JetBrains Mono', color: 'var(--accent)' }}>{n.target_asset}</span>
                </div>
              </div>

              {/* Channel Dispatches */}
              {n.channels && n.channels.length > 0 && (
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
                  {n.channels.map((ch, idx) => (
                    <div 
                      key={idx}
                      style={{
                        fontSize: '0.75rem',
                        padding: '4px 10px',
                        borderRadius: '5px',
                        background: 'rgba(0,0,0,0.3)',
                        border: '1px solid var(--border)',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '6px'
                      }}
                    >
                      <span style={{ color: 'var(--text-dim)' }}>{ch.name}:</span>
                      <span style={{ fontWeight: 700, color: ch.status === 'SKIPPED' ? 'var(--text-dim)' : '#22c55e' }}>
                        {ch.status}
                      </span>
                    </div>
                  ))}
                </div>
              )}

              {/* Executed Action Log */}
              {n.executed_actions && n.executed_actions.length > 0 && (
                <div style={{ background: '#080b11', padding: '12px 16px', borderRadius: '8px', border: '1px solid var(--border)', fontFamily: 'JetBrains Mono', fontSize: '0.78rem' }}>
                  <div style={{ fontSize: '0.7rem', textTransform: 'uppercase', color: 'var(--text-dim)', marginBottom: '6px', fontWeight: 700 }}>
                    Automated Containment Execution Log
                  </div>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
                    {n.executed_actions.map((act, idx) => (
                      <div key={idx} style={{ color: '#4ade80', display: 'flex', gap: '8px' }}>
                        <span>✓</span>
                        <span>{act}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

function severityColor(sev) {
  switch ((sev || '').toUpperCase()) {
    case 'CRITICAL': return '#ef4444';
    case 'HIGH': return '#f97316';
    case 'MEDIUM': return '#f59e0b';
    case 'LOW': return '#22c55e';
    default: return 'var(--accent)';
  }
}
