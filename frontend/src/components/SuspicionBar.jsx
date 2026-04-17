/** SuspicionBar — horizontal bar showing a 0..1 score with dynamic colour */
export default function SuspicionBar({ value }) {
    const pct = Math.round(value * 100)
    let colour = 'var(--low)'
    if (value >= 0.7) colour = 'var(--critical)'
    else if (value >= 0.5) colour = 'var(--high)'
    else if (value >= 0.3) colour = 'var(--medium)'

    return (
        <div className="suspicion-wrap">
            <div className="suspicion-bar-bg">
                <div
                    className="suspicion-bar-fill"
                    style={{ width: `${pct}%`, background: colour }}
                />
            </div>
            <span className="suspicion-label">{value.toFixed(2)}</span>
        </div>
    )
}
