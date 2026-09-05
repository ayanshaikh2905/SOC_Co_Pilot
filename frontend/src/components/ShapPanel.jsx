import { useEffect, useState } from 'react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts'
import { Cpu, ChevronDown, ChevronUp } from 'lucide-react'

const COLORS = {
  increases_risk: '#ef4444',
  decreases_risk: '#22c55e',
}

const GRADE_COLORS = {
  TruePositive: '#ef4444',
  BenignPositive: '#22c55e',
  FalsePositive: '#f59e0b',
}

export default function ShapPanel({ incidentId }) {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [expanded, setExpanded] = useState(false)

  useEffect(() => {
    if (!incidentId) return
    setLoading(true)
    setError(null)
    fetch(`/explain/${incidentId}`)
      .then(r => {
        if (!r.ok) throw new Error(`HTTP ${r.status}`)
        return r.json()
      })
      .then(d => { setData(d); setLoading(false) })
      .catch(e => { setError(e.message); setLoading(false) })
  }, [incidentId])

  const gradeColor = data ? GRADE_COLORS[data.prediction] || '#6366f1' : '#6366f1'

  return (
    <div className="glass-card" style={{ padding: '24px' }}>
      {/* Header */}
      <div
        style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', cursor: 'pointer' }}
        onClick={() => setExpanded(e => !e)}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <Cpu size={18} color="var(--accent)" />
          <h3 style={{ fontSize: '0.9rem', textTransform: 'uppercase', letterSpacing: '0.08em', color: 'var(--text-header)' }}>
            ML Explainability (SHAP)
          </h3>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          {data && (
            <span style={{
              background: gradeColor + '20',
              color: gradeColor,
              border: `1px solid ${gradeColor}40`,
              borderRadius: '6px',
              padding: '3px 10px',
              fontSize: '0.78rem',
              fontWeight: 700,
            }}>
              {data.prediction} &nbsp;·&nbsp; {(data.confidence * 100).toFixed(1)}%
            </span>
          )}
          {expanded ? <ChevronUp size={16} color="var(--text-dim)" /> : <ChevronDown size={16} color="var(--text-dim)" />}
        </div>
      </div>

      {/* Body */}
      {expanded && (
        <div style={{ marginTop: '20px' }}>
          {loading && (
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', color: 'var(--text-dim)' }}>
              <div className="spinner" style={{ width: 16, height: 16 }} />
              Loading SHAP explanation…
            </div>
          )}
          {error && <div className="error-banner">SHAP error: {error}</div>}
          {data && !loading && (
            <>
              {/* Reasoning */}
              <p style={{ color: 'var(--text-body)', fontSize: '0.92rem', lineHeight: '1.6', marginBottom: '24px' }}>
                {data.reasoning}
              </p>

              {/* SHAP Bar Chart */}
              {data.top_features && data.top_features.length > 0 && (
                <div style={{ marginBottom: '20px' }}>
                  <p style={{ fontSize: '0.8rem', color: 'var(--text-dim)', marginBottom: '12px', textTransform: 'uppercase', letterSpacing: '0.06em' }}>
                    Top Feature Contributions
                  </p>
                  <ResponsiveContainer width="100%" height={220}>
                    <BarChart
                      layout="vertical"
                      data={data.top_features.map(f => ({
                        name: f.feature
                          .replace('Category_', '')
                          .replace('MitreTechniques_', 'MITRE: ')
                          .replace(/_/g, ' ')
                          .slice(0, 28),
                        value: parseFloat(f.shap_value.toFixed(4)),
                        direction: f.direction,
                      }))}
                      margin={{ top: 0, right: 20, left: 10, bottom: 0 }}
                    >
                      <XAxis type="number" tick={{ fontSize: 10, fill: 'var(--text-dim)' }} />
                      <YAxis type="category" dataKey="name" width={140} tick={{ fontSize: 10, fill: 'var(--text-dim)' }} />
                      <Tooltip
                        contentStyle={{ background: 'var(--card-bg)', border: '1px solid var(--border)', borderRadius: 8 }}
                        labelStyle={{ color: 'var(--text-header)', fontSize: 11 }}
                        formatter={(v) => [v.toFixed(4), 'SHAP value']}
                      />
                      <Bar dataKey="value" radius={[0, 4, 4, 0]}>
                        {data.top_features.map((f, i) => (
                          <Cell key={i} fill={COLORS[f.direction] || '#6366f1'} />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                  <div style={{ display: 'flex', gap: '20px', marginTop: '10px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                      <div style={{ width: 10, height: 10, borderRadius: 2, background: COLORS.increases_risk }} />
                      <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)' }}>Increases Risk</span>
                    </div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                      <div style={{ width: 10, height: 10, borderRadius: 2, background: COLORS.decreases_risk }} />
                      <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)' }}>Decreases Risk</span>
                    </div>
                  </div>
                </div>
              )}
            </>
          )}
        </div>
      )}
    </div>
  )
}
