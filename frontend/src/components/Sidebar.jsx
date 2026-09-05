import React from 'react';
import { NavLink } from 'react-router-dom';
import { 
  LayoutDashboard, 
  ListTree, 
  ShieldAlert, 
  Settings, 
  Database,
  Search,
  Activity,
  Network,
  LogOut,
  Target,
  Bell
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useWebSocket } from '../hooks/useWebSocket';

const Sidebar = () => {
  const { user, logout } = useAuth();
  const { unreadCount } = useWebSocket();

  return (
    <aside className="sidebar">
      <div className="sidebar-logo">
        <ShieldAlert size={28} className="text-secondary" color="#38bdf8" />
        <span className="text-gradient">SOC Co-Pilot</span>
      </div>

      <nav style={{ flex: 1 }}>
        <SidebarLink to="/dashboard" icon={<LayoutDashboard size={20} />} label="Analytics" />
        <SidebarLink to="/logs" icon={<Database size={20} />} label="Raw Logs" />
        <SidebarLink 
          to="/notifications" 
          icon={
            <div style={{ position: 'relative', display: 'flex', alignItems: 'center' }}>
              <Bell size={20} />
              {unreadCount > 0 && (
                <span style={{
                  position: 'absolute',
                  top: '-5px',
                  right: '-7px',
                  background: '#ef4444',
                  color: 'white',
                  fontSize: '0.65rem',
                  fontWeight: '800',
                  padding: '2px 5px',
                  borderRadius: '10px',
                  lineHeight: 1,
                  boxShadow: '0 0 8px rgba(239, 68, 68, 0.8)',
                  animation: 'pulseBadge 2s infinite'
                }}>
                  {unreadCount > 99 ? '99+' : unreadCount}
                </span>
              )}
            </div>
          } 
          label="Notifications" 
        />
        <SidebarLink to="/threats" icon={<Activity size={20} />} label="Threat Intel" />
        <SidebarLink to="/mitre" icon={<Target size={20} />} label="MITRE ATT&CK" />
      </nav>

      <div className="sidebar-footer" style={{ borderTop: '1px solid var(--border)', paddingTop: '20px', display: 'flex', flexDirection: 'column', gap: '10px' }}>
        {user && (
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px', padding: '10px', background: 'rgba(255,255,255,0.05)', borderRadius: '8px' }}>
            {user.picture ? (
              <img src={user.picture} alt="Avatar" style={{ width: '32px', height: '32px', borderRadius: '50%' }} />
            ) : (
              <div style={{ width: '32px', height: '32px', borderRadius: '50%', background: 'var(--accent)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 'bold' }}>
                {user.name?.charAt(0).toUpperCase()}
              </div>
            )}
            <div style={{ overflow: 'hidden' }}>
              <div style={{ fontSize: '0.9rem', fontWeight: 'bold', whiteSpace: 'nowrap', textOverflow: 'ellipsis', overflow: 'hidden' }}>{user.name}</div>
              <div style={{ fontSize: '0.75rem', color: 'var(--text-dim)', whiteSpace: 'nowrap', textOverflow: 'ellipsis', overflow: 'hidden' }}>{user.email}</div>
            </div>
          </div>
        )}
        <SidebarLink to="/settings" icon={<Settings size={20} />} label="Settings" />
        <button 
          onClick={logout}
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '12px',
            background: 'none',
            border: 'none',
            color: 'var(--text-body)',
            padding: '12px',
            width: '100%',
            cursor: 'pointer',
            fontSize: '1rem',
            textAlign: 'left',
            borderRadius: '8px',
            transition: 'background 0.2s',
          }}
          onMouseEnter={(e) => e.currentTarget.style.background = 'rgba(255, 68, 68, 0.1)'}
          onMouseLeave={(e) => e.currentTarget.style.background = 'none'}
        >
          <LogOut size={20} color="#ef4444" />
          <span style={{ color: '#ef4444' }}>Log Out</span>
        </button>
      </div>
    </aside>
  );
};

const SidebarLink = ({ to, icon, label, end = false }) => (
  <NavLink 
    to={to} 
    end={end}
    className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}
  >
    {icon}
    <span>{label}</span>
  </NavLink>
);

export default Sidebar;
