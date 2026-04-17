import { useState } from 'react';

export default function SimulationControls() {
    const [loading, setLoading] = useState(false);

    const triggerSimulation = async (scenario) => {
        setLoading(true);
        try {
            const res = await fetch(`/api/incidents/simulate/${scenario}`, { method: 'POST' });
            if (!res.ok) console.error("Failed to trigger simulation");
        } catch (e) {
            console.error(e);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="card animate-slide-up" style={{ marginBottom: '1rem' }}>
            <h3 style={{ marginTop: 0 }}>Attack Simulation Controls</h3>
            <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
                <button className="nav-btn" onClick={() => triggerSimulation('bruteforce')} disabled={loading}>
                    Simulate Brute Force
                </button>
                <button className="nav-btn" onClick={() => triggerSimulation('lateral_movement')} disabled={loading}>
                    Simulate Lateral Movement
                </button>
                <button className="nav-btn" onClick={() => triggerSimulation('ransomware')} disabled={loading}>
                    Simulate Ransomware
                </button>
                <button className="nav-btn" onClick={() => triggerSimulation('token_theft')} disabled={loading}>
                    Simulate Token Theft
                </button>
            </div>
        </div>
    );
}
