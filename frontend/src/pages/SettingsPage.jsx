import React from 'react';
import { useAuth } from '../context/AuthContext';
import { User, Bell, Shield, Moon, Monitor } from 'lucide-react';

export default function SettingsPage() {
  const { user } = useAuth();
  const [isLightMode, setIsLightMode] = React.useState(() => {
    return localStorage.getItem('theme') === 'light';
  });

  const toggleTheme = () => {
    if (isLightMode) {
      document.body.classList.remove('light-theme');
      localStorage.setItem('theme', 'dark');
      setIsLightMode(false);
    } else {
      document.body.classList.add('light-theme');
      localStorage.setItem('theme', 'light');
      setIsLightMode(true);
    }
  };

  return (
    <div className="page-container animate-fade-in">
      <header className="page-header">
        <h1 className="page-title">Settings</h1>
        <p className="text-dim">Manage your account and interface preferences.</p>
      </header>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr', gap: '24px', maxWidth: '800px' }}>
        
        {/* Profile Card */}
        <div className="card">
          <h3 style={{ display: 'flex', alignItems: 'center', gap: '8px', marginTop: 0, borderBottom: '1px solid var(--border)', paddingBottom: '16px' }}>
            <User size={20} className="text-accent" /> Analyst Profile
          </h3>
          
          <div style={{ display: 'flex', alignItems: 'center', gap: '20px', marginTop: '20px' }}>
            {user?.picture ? (
              <img src={user.picture} alt="Profile" style={{ width: '80px', height: '80px', borderRadius: '50%', objectFit: 'cover', border: '2px solid var(--border)' }} />
            ) : (
              <div style={{ width: '80px', height: '80px', borderRadius: '50%', background: 'var(--accent)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '2rem', fontWeight: 'bold' }}>
                {user?.name?.charAt(0) || 'A'}
              </div>
            )}
            
            <div style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
              <div style={{ fontSize: '1.25rem', fontWeight: 'bold', color: 'var(--text-header)' }}>{user?.name || 'Guest Analyst'}</div>
              <div style={{ color: 'var(--text-dim)' }}>{user?.email || 'N/A'}</div>
              <div style={{ display: 'inline-block', background: 'rgba(56, 189, 248, 0.1)', color: 'var(--accent)', padding: '4px 12px', borderRadius: '12px', fontSize: '0.8rem', fontWeight: 'bold', marginTop: '8px', width: 'fit-content' }}>
                Standard Role
              </div>
            </div>
          </div>
        </div>

        {/* Preferences */}
        <div className="card">
          <h3 style={{ display: 'flex', alignItems: 'center', gap: '8px', marginTop: 0, borderBottom: '1px solid var(--border)', paddingBottom: '16px' }}>
            <Monitor size={20} className="text-accent" /> Preferences
          </h3>
          
          <div style={{ display: 'flex', flexDirection: 'column', gap: '16px', marginTop: '20px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div>
                <div style={{ fontWeight: '600', color: 'var(--text-header)' }}>Theme Selection</div>
                <div style={{ fontSize: '0.85rem', color: 'var(--text-dim)' }}>Switch between Dark Mode (recommended for investigations) and Light Mode.</div>
              </div>
              <button 
                onClick={toggleTheme}
                style={{ 
                  background: isLightMode ? 'rgba(56, 189, 248, 0.1)' : 'var(--border)', 
                  border: isLightMode ? '1px solid var(--accent)' : '1px solid transparent',
                  color: isLightMode ? 'var(--accent)' : 'var(--text-body)',
                  padding: '6px 16px', 
                  borderRadius: '20px', 
                  fontSize: '0.85rem', 
                  cursor: 'pointer',
                  fontWeight: 'bold',
                  minWidth: '100px',
                  transition: 'all 0.2s'
                }}
              >
                {isLightMode ? 'Light Theme' : 'Dark Theme'}
              </button>
            </div>
          </div>
        </div>

        {/* Security Summary */}
        <div className="card">
          <h3 style={{ display: 'flex', alignItems: 'center', gap: '8px', marginTop: 0, borderBottom: '1px solid var(--border)', paddingBottom: '16px' }}>
            <Shield size={20} className="text-accent" /> Account Security
          </h3>
          
          <div style={{ display: 'flex', flexDirection: 'column', gap: '16px', marginTop: '20px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div>
                <div style={{ fontWeight: '600', color: 'var(--text-header)' }}>Connected Account</div>
                <div style={{ fontSize: '0.85rem', color: 'var(--text-dim)' }}>Authenticated securely via Google Identity Services.</div>
              </div>
              <div style={{ background: 'rgba(16, 185, 129, 0.1)', color: '#10b981', padding: '6px 12px', borderRadius: '20px', fontSize: '0.85rem', fontWeight: 'bold' }}>
                Protected
              </div>
            </div>
          </div>
        </div>

      </div>
    </div>
  );
}
