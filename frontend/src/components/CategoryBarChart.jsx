import { useState, useEffect } from 'react'
import {
    BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip,
    ResponsiveContainer, Cell
} from 'recharts'
import { useWebSocket } from '../hooks/useWebSocket'

// A nice palette that rotates
const PALETTE = [
    '#7c6af7', '#0095ff', '#00e096', '#ff3d71',
    '#ffaa00', '#ff7c48', '#00b2ff', '#a855f7',
]

const CustomTooltip = ({ active, payload, label }) => {
    if (!active || !payload?.length) return null
    return (
        <div className="chart-tooltip">
            <p className="chart-tooltip-label">{label}</p>
            <p style={{ color: payload[0].fill, margin: '2px 0', fontSize: 12 }}>
                Alerts: <strong>{payload[0].value}</strong>
            </p>
        </div>
    )
}

export default function CategoryBarChart() {
    const { latestAlert } = useWebSocket()
    const [cats, setCats] = useState({})

    useEffect(() => {
        if (!latestAlert) return
        const cat = latestAlert.Category || 'Unknown'
        setCats(prev => ({ ...prev, [cat]: (prev[cat] || 0) + 1 }))
    }, [latestAlert])

    const data = Object.entries(cats)
        .sort((a, b) => b[1] - a[1])
        .slice(0, 8)
        .map(([name, value]) => ({ name, value }))

    if (data.length === 0) {
        return (
            <div className="chart-card">
                <div className="chart-title">🗂 Alerts by Category</div>
                <div className="chart-empty">Waiting for live alerts…</div>
            </div>
        )
    }

    return (
        <div className="chart-card">
            <div className="chart-title">🗂 Alerts by Category (live)</div>
            <ResponsiveContainer width="100%" height={220}>
                <BarChart
                    data={data}
                    layout="vertical"
                    margin={{ top: 4, right: 16, left: 8, bottom: 4 }}
                    barCategoryGap="25%"
                >
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" horizontal={false} />
                    <XAxis
                        type="number"
                        tick={{ fill: '#8888aa', fontSize: 10 }}
                        tickLine={false}
                        axisLine={false}
                        allowDecimals={false}
                    />
                    <YAxis
                        type="category"
                        dataKey="name"
                        tick={{ fill: '#c0c0d0', fontSize: 11 }}
                        tickLine={false}
                        axisLine={false}
                        width={140}
                    />
                    <Tooltip content={<CustomTooltip />} cursor={{ fill: 'rgba(255,255,255,0.04)' }} />
                    <Bar dataKey="value" radius={[0, 4, 4, 0]}>
                        {data.map((_, i) => (
                            <Cell key={i} fill={PALETTE[i % PALETTE.length]} />
                        ))}
                    </Bar>
                </BarChart>
            </ResponsiveContainer>
        </div>
    )
}
