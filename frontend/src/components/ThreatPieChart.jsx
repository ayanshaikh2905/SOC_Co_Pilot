import {
    PieChart, Pie, Cell, Tooltip, Legend, ResponsiveContainer
} from 'recharts'

const SEV_COLORS = {
    CRITICAL: '#ff3d71',
    HIGH:     '#ffaa00',
    MEDIUM:   '#0095ff',
    LOW:      '#00e096',
}

const GRADE_COLORS = {
    TruePositive:    '#ff3d71',
    BenignPositive:  '#ffaa00',
    FalsePositive:   '#0095ff',
    Unknown:         '#4a4a6a',
}

const CustomTooltip = ({ active, payload }) => {
    if (!active || !payload?.length) return null
    const { name, value } = payload[0]
    return (
        <div className="chart-tooltip">
            <p style={{ color: payload[0].payload.fill, fontSize: 12, margin: 0 }}>
                {name}: <strong>{value}</strong>
            </p>
        </div>
    )
}

const renderCustomLabel = ({ cx, cy, midAngle, innerRadius, outerRadius, percent }) => {
    if (percent < 0.05) return null
    const RADIAN = Math.PI / 180
    const r = innerRadius + (outerRadius - innerRadius) * 0.55
    const x = cx + r * Math.cos(-midAngle * RADIAN)
    const y = cy + r * Math.sin(-midAngle * RADIAN)
    return (
        <text x={x} y={y} fill="#fff" textAnchor="middle" dominantBaseline="central" fontSize={11} fontWeight={600}>
            {`${(percent * 100).toFixed(0)}%`}
        </text>
    )
}

export default function ThreatPieChart({ stats }) {
    if (!stats) return (
        <div className="chart-card" style={{ flex: 1 }}>
            <div className="chart-title">🎯 Threat Breakdown</div>
            <div className="chart-empty">Loading…</div>
        </div>
    )

    const sevData = Object.entries(stats.flag_severity_breakdown || {})
        .map(([name, value]) => ({ name, value, fill: SEV_COLORS[name] || '#777' }))

    const gradeData = Object.entries(stats.incident_grades || {})
        .map(([name, value]) => ({ name, value, fill: GRADE_COLORS[name] || '#777' }))

    return (
        <div style={{ display: 'flex', gap: 12, flex: 1 }}>
            {/* Severity Donut */}
            <div className="chart-card" style={{ flex: 1, minWidth: 0 }}>
                <div className="chart-title">🚨 Flag Severity</div>
                {sevData.length === 0 ? (
                    <div className="chart-empty">No flags yet</div>
                ) : (
                    <ResponsiveContainer width="100%" height={220}>
                        <PieChart>
                            <Pie
                                data={sevData}
                                cx="50%"
                                cy="50%"
                                innerRadius={52}
                                outerRadius={80}
                                paddingAngle={3}
                                dataKey="value"
                                labelLine={false}
                                label={renderCustomLabel}
                            >
                                {sevData.map((entry, i) => (
                                    <Cell key={i} fill={entry.fill} stroke="transparent" />
                                ))}
                            </Pie>
                            <Tooltip content={<CustomTooltip />} />
                            <Legend wrapperStyle={{ fontSize: 11, color: '#aaa' }} />
                        </PieChart>
                    </ResponsiveContainer>
                )}
            </div>

            {/* Grade Donut */}
            <div className="chart-card" style={{ flex: 1, minWidth: 0 }}>
                <div className="chart-title">📊 Incident Grades</div>
                {gradeData.length === 0 ? (
                    <div className="chart-empty">No grade data yet</div>
                ) : (
                    <ResponsiveContainer width="100%" height={220}>
                        <PieChart>
                            <Pie
                                data={gradeData}
                                cx="50%"
                                cy="50%"
                                innerRadius={52}
                                outerRadius={80}
                                paddingAngle={3}
                                dataKey="value"
                                labelLine={false}
                                label={renderCustomLabel}
                            >
                                {gradeData.map((entry, i) => (
                                    <Cell key={i} fill={entry.fill} stroke="transparent" />
                                ))}
                            </Pie>
                            <Tooltip content={<CustomTooltip />} />
                            <Legend wrapperStyle={{ fontSize: 11, color: '#aaa' }} />
                        </PieChart>
                    </ResponsiveContainer>
                )}
            </div>
        </div>
    )
}
