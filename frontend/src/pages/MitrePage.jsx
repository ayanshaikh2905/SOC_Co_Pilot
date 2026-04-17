import React, { useState } from 'react';
import { Target, Info, Shield, Search, ChevronRight } from 'lucide-react';
import { mitreTactics } from '../data/mitreData';

export default function MitrePage() {
  const [activeTactic, setActiveTactic] = useState(mitreTactics[0]);
  const [activeTechnique, setActiveTechnique] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');

  const filteredTactics = mitreTactics.filter(
    (t) =>
      t.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      t.techniques.some((tech) => tech.name.toLowerCase().includes(searchTerm.toLowerCase()))
  );

  return (
    <div className="page-container" style={{ padding: '2rem', height: '100%', display: 'flex', flexDirection: 'column' }}>
      <header className="page-header" style={{ marginBottom: '2rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <h1 style={{ display: 'flex', alignItems: 'center', gap: '10px', margin: 0 }}>
            <Target className="text-secondary" size={28} />
            MITRE ATT&CK® Matrix
          </h1>
          <p className="text-dim" style={{ margin: '5px 0 0 0' }}>
            Explore tactics, techniques, and procedures (TTPs) observed in the wild.
          </p>
        </div>
        
        <div style={{ position: 'relative' }}>
          <Search size={18} style={{ position: 'absolute', left: '12px', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-dim)' }} />
          <input
            type="text"
            placeholder="Search tactics or techniques..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            style={{
              padding: '10px 10px 10px 36px',
              borderRadius: '8px',
              border: '1px solid var(--border)',
              background: 'var(--bg-card)',
              color: 'var(--text-body)',
              width: '280px',
              outline: 'none'
            }}
          />
        </div>
      </header>

      <div style={{ display: 'flex', gap: '24px', flex: 1, overflow: 'hidden' }}>
        {/* Tactics List */}
        <div style={{ 
          width: '320px', 
          background: 'var(--bg-card)', 
          border: '1px solid var(--border)', 
          borderRadius: '12px',
          display: 'flex',
          flexDirection: 'column',
          overflow: 'hidden'
        }}>
          <div style={{ padding: '16px', borderBottom: '1px solid var(--border)', background: 'rgba(255,255,255,0.02)' }}>
            <h3 style={{ margin: 0, fontSize: '1rem', color: 'var(--text-heading)' }}>Tactics ({filteredTactics.length})</h3>
          </div>
          <div style={{ overflowY: 'auto', flex: 1, padding: '10px' }}>
            {filteredTactics.map((tactic) => (
              <div
                key={tactic.id}
                onClick={() => { setActiveTactic(tactic); setActiveTechnique(null); }}
                style={{
                  padding: '12px 16px',
                  borderRadius: '8px',
                  cursor: 'pointer',
                  marginBottom: '4px',
                  background: activeTactic?.id === tactic.id ? 'rgba(56, 189, 248, 0.1)' : 'transparent',
                  borderLeft: activeTactic?.id === tactic.id ? '3px solid var(--secondary)' : '3px solid transparent',
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  transition: 'all 0.2s ease'
                }}
                onMouseEnter={(e) => { if (activeTactic?.id !== tactic.id) e.currentTarget.style.background = 'rgba(255,255,255,0.05)'; }}
                onMouseLeave={(e) => { if (activeTactic?.id !== tactic.id) e.currentTarget.style.background = 'transparent'; }}
              >
                <div>
                  <div style={{ fontWeight: activeTactic?.id === tactic.id ? '600' : '500', color: activeTactic?.id === tactic.id ? 'var(--secondary)' : 'var(--text-body)' }}>
                    {tactic.name}
                  </div>
                  <div style={{ fontSize: '0.75rem', color: 'var(--text-dim)', marginTop: '2px' }}>
                    {tactic.id}
                  </div>
                </div>
                <ChevronRight size={16} color={activeTactic?.id === tactic.id ? 'var(--secondary)' : 'var(--text-dim)'} />
              </div>
            ))}
          </div>
        </div>

        {/* Tactic / Technique Details */}
        <div style={{ flex: 1, display: 'flex', flexDirection: 'column', gap: '24px', overflowY: 'auto' }}>
          {activeTactic ? (
            <div style={{ background: 'var(--bg-card)', border: '1px solid var(--border)', borderRadius: '12px', padding: '24px' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '16px' }}>
                <div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '8px' }}>
                    <span style={{ background: 'rgba(56, 189, 248, 0.1)', color: 'var(--secondary)', padding: '4px 10px', borderRadius: '4px', fontSize: '0.85rem', fontWeight: 'bold' }}>
                      {activeTactic.id}
                    </span>
                    <h2 style={{ margin: 0, color: 'var(--text-heading)' }}>{activeTactic.name}</h2>
                  </div>
                  <p style={{ color: 'var(--text-body)', lineHeight: '1.6', margin: 0 }}>
                    {activeTactic.description}
                  </p>
                </div>
              </div>

              {/* Techniques List inside Tactic */}
              <div style={{ marginTop: '32px' }}>
                <h3 style={{ borderBottom: '1px solid var(--border)', paddingBottom: '12px', marginBottom: '16px', color: 'var(--text-heading)', display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <Shield size={20} className="text-accent" />
                  Techniques under {activeTactic.name}
                </h3>
                
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))', gap: '16px' }}>
                  {activeTactic.techniques.map((tech) => (
                    <div
                      key={tech.id}
                      onClick={() => setActiveTechnique(tech.id === activeTechnique?.id ? null : tech)}
                      style={{
                        background: activeTechnique?.id === tech.id ? 'rgba(56, 189, 248, 0.05)' : 'rgba(0,0,0,0.2)',
                        border: activeTechnique?.id === tech.id ? '1px solid var(--secondary)' : '1px solid var(--border)',
                        borderRadius: '8px',
                        padding: '16px',
                        cursor: 'pointer',
                        transition: 'all 0.2s',
                      }}
                      onMouseEnter={(e) => { if (activeTechnique?.id !== tech.id) e.currentTarget.style.border = '1px solid var(--text-dim)'; }}
                      onMouseLeave={(e) => { if (activeTechnique?.id !== tech.id) e.currentTarget.style.border = '1px solid var(--border)'; }}
                    >
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
                        <span style={{ fontSize: '0.8rem', color: 'var(--text-dim)', fontWeight: 'bold' }}>{tech.id}</span>
                        <Info size={14} color="var(--text-dim)" />
                      </div>
                      <div style={{ fontWeight: '600', color: 'var(--text-body)', marginBottom: '8px' }}>{tech.name}</div>
                      
                      {activeTechnique?.id === tech.id && (
                        <div style={{ 
                          marginTop: '12px', 
                          paddingTop: '12px', 
                          borderTop: '1px solid rgba(255,255,255,0.1)',
                          fontSize: '0.9rem',
                          color: 'var(--text-body)',
                          lineHeight: '1.5'
                        }}>
                          {tech.description}
                        </div>
                      )}
                    </div>
                  ))}
                  {activeTactic.techniques.length === 0 && (
                    <div className="text-dim">No techniques found for this tactic.</div>
                  )}
                </div>
              </div>
            </div>
          ) : (
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '100%', color: 'var(--text-dim)' }}>
              Select a tactic to view details
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
