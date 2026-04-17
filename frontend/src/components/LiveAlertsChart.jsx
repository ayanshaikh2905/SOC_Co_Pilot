import { useState, useEffect, useRef } from 'react'
import {
    AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, Legend,
    ResponsiveContainer
} from 'recharts'
import { useWebSocket } from '../hooks/useWebSocket'

const MAX_POINTS = 30          // keep last 30 ticks (one per alert event)
const SEV_COLORS = {
    CRITICAL: '#ff3d71',
    HIGH:     '#ffaa00',
    MEDIUM:   '#0095ff',
    LOW:      '#00e096',
    NONE:     '#4a4a6a',
}

function nowLabel() {
    return new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' })
}

const CustomTooltip = ({ active, payload, label }) => {
    if (!active || !payload?.length) return null
    return (
        <div className="chart-tooltip">
            <p className="chart-tooltip-label">{label}</p>
            {payload.map(p => (
                <p key={p.name} style={{ color: p.color, margin: '2px 0', fontSize: 12 }}>
                    {p.name}: {p.value}
                </p>
            ))}
        </div>
    )
}

export default function LiveAlertsChart() {
    const { latestAlert } = useWebSocket()

    // Running totals per severity per tick
    const [series, setSeries] = useState([])
    const tickRef = useRef({ CRITICAL: 0, HIGH: 0, MEDIUM: 0, LOW: 0, NONE: 0 })
    const timerRef = useRef(null)

    // Bundle into 2-second ticks so the chart doesn't update on every single alert
    useEffect(() => {
        if (!timerRef.current) {
            timerRef.current = setInterval(() => {
                const snap = { ...tickRef.current }
                const hasActivity = Object.values(snap).some(v => v > 0)
                if (hasActivity) {
                    setSeries(prev => {
                        const next = [...prev, { time: nowLabel(), ...snap }]
                        return next.length > MAX_POINTS ? next.slice(next.length - MAX_POINTS) : next
                    })
                    tickRef.current = { CRITICAL: 0, HIGH: 0, MEDIUM: 0, LOW: 0, NONE: 0 }
                }
            }, 2000)
        }
        return () => {
            if (timerRef.current) {
                clearInterval(timerRef.current)
                timerRef.current = null
            }
        }
    }, [])

    useEffect(() => {
        if (!latestAlert) return
        // Derive severity from SuspicionLevel since raw alerts don't have it directly
        const sl = latestAlert.SuspicionLevel ?? 0
        let sev = 'NONE'
        if      (sl >= 0.85) sev = 'CRITICAL'
        else if (sl >= 0.65) sev = 'HIGH'
        else if (sl >= 0.40) sev = 'MEDIUM'
        else if (sl >  0.0)  sev = 'LOW'
        tickRef.current[sev] = (tickRef.current[sev] || 0) + 1
    }, [latestAlert])

    if (series.length === 0) {
        return (
            <div className="chart-card">
                <div className="chart-title">📈 Live Alert Volume</div>
                <div className="chart-empty">Waiting for live alert data…</div>
            </div>
        )
    }

    return (
        <div className="chart-card">
            <div className="chart-title">📈 Live Alert Volume (rolling)</div>
            <ResponsiveContainer width="100%" height={220}>
                <AreaChart data={series} margin={{ top: 8, right: 12, left: -16, bottom: 0 }}>
                    <defs>
                        {Object.entries(SEV_COLORS).map(([sev, col]) => (
                            <linearGradient key={sev} id={`grad-${sev}`} x1="0" y1="0" x2="0" y2="1">
                                <stop offset="5%"  stopColor={col} stopOpacity={0.35} />
                                <stop offset="95%" stopColor={col} stopOpacity={0.0} />
                            </linearGradient>
                        ))}
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" />
                    <XAxis dataKey="time" tick={{ fill: '#8888aa', fontSize: 10 }} tickLine={false} interval="preserveStartEnd" />
                    <YAxis tick={{ fill: '#8888aa', fontSize: 10 }} tickLine={false} allowDecimals={false} />
                    <Tooltip content={<CustomTooltip />} />
                    <Legend wrapperStyle={{ fontSize: 11, color: '#aaa' }} />
                    {['CRITICAL', 'HIGH', 'MEDIUM', 'LOW'].map(sev => (
                        <Area
                            key={sev}
                            type="monotone"
                            dataKey={sev}
                            stackId="1"
                            stroke={SEV_COLORS[sev]}
                            fill={`url(#grad-${sev})`}
                            strokeWidth={1.5}
                            dot={false}
                            activeDot={{ r: 3 }}
                        />
                    ))}
                </AreaChart>
            </ResponsiveContainer>
        </div>
    )
}
