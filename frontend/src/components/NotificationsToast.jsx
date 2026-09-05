import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Bell, X, ArrowUpRight, ShieldAlert, Zap } from 'lucide-react';
import { useWebSocket } from '../context/WebSocketContext';

export default function NotificationsToast() {
  const navigate = useNavigate();
  const { latestNotification, clearLatestNotification } = useWebSocket();
  const [activeToast, setActiveToast] = useState(null);
  const [visible, setVisible] = useState(false);

  useEffect(() => {
    if (latestNotification) {
      setActiveToast(latestNotification);
      setVisible(true);

      // Auto dismiss after 7 seconds
      const timer = setTimeout(() => {
        setVisible(false);
        setTimeout(clearLatestNotification, 300);
      }, 7000);

      return () => clearTimeout(timer);
    }
  }, [latestNotification, clearLatestNotification]);

  if (!activeToast || !visible) return null;

  const handleDismiss = () => {
    setVisible(false);
    setTimeout(clearLatestNotification, 300);
  };

  const handleInvestigate = () => {
    navigate(`/incident/${activeToast.incident_id}`);
    handleDismiss();
  };

  const getSeverityStyle = (sev) => {
    switch ((sev || '').toUpperCase()) {
      case 'CRITICAL':
        return { color: '#ef4444', border: 'rgba(239, 68, 68, 0.4)', bg: 'rgba(239, 68, 68, 0.12)' };
      case 'HIGH':
        return { color: '#f97316', border: 'rgba(249, 115, 22, 0.4)', bg: 'rgba(249, 115, 22, 0.12)' };
      case 'MEDIUM':
        return { color: '#f59e0b', border: 'rgba(245, 158, 11, 0.4)', bg: 'rgba(245, 158, 11, 0.12)' };
      default:
        return { color: '#38bdf8', border: 'rgba(56, 189, 248, 0.4)', bg: 'rgba(56, 189, 248, 0.12)' };
    }
  };

  const style = getSeverityStyle(activeToast.severity);

  return (
    <div
      style={{
        position: 'fixed',
        bottom: '24px',
        right: '24px',
        zIndex: 9999,
        maxWidth: '420px',
        width: 'calc(100vw - 48px)',
        background: '#0e1726',
        border: `1px solid ${style.border}`,
        borderRadius: '12px',
        boxShadow: `0 10px 30px rgba(0,0,0,0.6), 0 0 20px ${style.bg}`,
        padding: '16px 20px',
        color: 'var(--text-header)',
        backdropFilter: 'blur(12px)',
        animation: 'toastSlideIn 0.3s cubic-bezier(0.16, 1, 0.3, 1)',
        display: 'flex',
        flexDirection: 'column',
        gap: '12px'
      }}
    >
      {/* Toast Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <div style={{ padding: '6px', background: style.bg, borderRadius: '8px', display: 'flex' }}>
            <ShieldAlert size={18} color={style.color} />
          </div>
          <span style={{ fontSize: '0.75rem', fontWeight: 800, color: style.color, background: style.bg, padding: '2px 8px', borderRadius: '4px', textTransform: 'uppercase' }}>
            {activeToast.severity}
          </span>
          {activeToast.priority === 'P1' && (
            <span style={{ fontSize: '0.7rem', fontWeight: 800, color: '#ef4444', background: 'rgba(239, 68, 68, 0.2)', padding: '2px 6px', borderRadius: '4px' }}>
              P1 CRITICAL
            </span>
          )}
        </div>

        <button
          onClick={handleDismiss}
          style={{ background: 'none', border: 'none', color: 'var(--text-dim)', cursor: 'pointer', padding: '4px', display: 'flex', borderRadius: '4px' }}
        >
          <X size={18} />
        </button>
      </div>

      {/* Toast Content */}
      <div>
        <h5 style={{ fontSize: '0.95rem', fontWeight: 700, margin: '0 0 4px 0', color: '#f8fafc', lineHeight: 1.3 }}>
          {activeToast.title}
        </h5>
        <div style={{ fontSize: '0.8rem', color: 'var(--text-dim)', fontFamily: 'JetBrains Mono' }}>
          Target: <span style={{ color: 'var(--accent)' }}>{activeToast.target_asset}</span>
        </div>
      </div>

      {/* Action Buttons */}
      <div style={{ display: 'flex', gap: '10px', marginTop: '4px' }}>
        <button
          onClick={handleInvestigate}
          style={{
            flex: 1,
            background: style.bg,
            border: `1px solid ${style.border}`,
            color: style.color,
            padding: '8px 12px',
            borderRadius: '6px',
            fontSize: '0.8rem',
            fontWeight: 700,
            cursor: 'pointer',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            gap: '6px',
            transition: 'all 0.2s'
          }}
        >
          <span>Investigate #{activeToast.incident_id}</span>
          <ArrowUpRight size={14} />
        </button>

        <button
          onClick={handleDismiss}
          style={{
            background: 'rgba(255,255,255,0.05)',
            border: '1px solid var(--border)',
            color: 'var(--text-dim)',
            padding: '8px 14px',
            borderRadius: '6px',
            fontSize: '0.8rem',
            fontWeight: 600,
            cursor: 'pointer'
          }}
        >
          Dismiss
        </button>
      </div>

      <style>{`
        @keyframes toastSlideIn {
          from {
            transform: translateY(100%) scale(0.9);
            opacity: 0;
          }
          to {
            transform: translateY(0) scale(1);
            opacity: 1;
          }
        }
      `}</style>
    </div>
  );
}
