import { useState, useEffect } from 'react';
import { MapContainer, TileLayer, Marker, Popup, Polyline, useMap } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import { useWebSocket } from '../hooks/useWebSocket';

// Fix Leaflet's default icon paths for React
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
    iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png',
    iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png',
    shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
});

// A custom red icon for attacker origin
const attackerIcon = new L.Icon({
    iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-red.png',
    shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
    iconSize: [25, 41],
    iconAnchor: [12, 41],
    popupAnchor: [1, -34],
    shadowSize: [41, 41]
});

// A custom blue icon for target destination
const targetIcon = new L.Icon({
    iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-blue.png',
    shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
    iconSize: [25, 41],
    iconAnchor: [12, 41],
    popupAnchor: [1, -34],
    shadowSize: [41, 41]
});


// Very rough static locations for country codes (for demo purposes)
const COUNTRY_COORDS = {
    'US': [37.0902, -95.7129],
    'RU': [61.5240, 105.3188],
    'CN': [35.8617, 104.1954],
    'DE': [51.1657, 10.4515],
    'BR': [-14.2350, -51.9253],
    'IN': [20.5937, 78.9629],
    'NL': [52.1326, 5.2913],
    'Unknown': [0, 0]
};

// Component to recenter map slightly when new attack happens
function MapUpdater({ attacks }) {
    const map = useMap();
    useEffect(() => {
        if (attacks.length > 0) {
            const latest = attacks[attacks.length - 1];
            map.flyTo(latest.targetLoc, 2, { duration: 1.5 });
        }
    }, [attacks, map]);
    return null;
}

export default function AttackMap() {
    const { latestAlert } = useWebSocket();
    const [attacks, setAttacks] = useState([]);

    useEffect(() => {
        if (latestAlert) {
            const countryCode = latestAlert.CountryCode || 'Unknown';
            const attackerLoc = COUNTRY_COORDS[countryCode] || [0, 0];
            // Treat US as the "home" target location for this simulation
            const targetLoc = COUNTRY_COORDS['US'];

            // Only add path if the attacker is outside the home country
            if (countryCode !== 'US') {
                setAttacks(prev => {
                    const newAttacks = [...prev, {
                        id: Date.now() + Math.random(),
                        attackerLoc,
                        targetLoc,
                        ip: latestAlert.IpAddress,
                        country: countryCode,
                        title: latestAlert.AlertTitle
                    }];
                    if (newAttacks.length > 20) newAttacks.shift();
                    return newAttacks;
                });
            }
        }
    }, [latestAlert]);

    return (
        <div className="card" style={{ height: '400px', padding: 0, overflow: 'hidden', position: 'relative' }}>
            <MapContainer
                center={[20, 0]}
                zoom={2}
                style={{ height: '100%', width: '100%', background: 'transparent' }}
                zoomControl={false}
            >
                <TileLayer
                    url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
                    attribution='&copy; <a href="https://carto.com/">CartoDB</a>'
                />
                <MapUpdater attacks={attacks} />

                {/* Draw targets */}
                <Marker position={COUNTRY_COORDS['US']} icon={targetIcon}>
                    <Popup>Corp HQ (US)</Popup>
                </Marker>

                {/* Draw attacker markers and paths */}
                {attacks.map((attack) => (
                    <div key={attack.id}>
                        <Marker position={attack.attackerLoc} icon={attackerIcon}>
                            <Popup>
                                <strong>Origin:</strong> {attack.country}<br />
                                <strong>IP:</strong> {attack.ip}<br />
                                <strong>Alert:</strong> {attack.title}
                            </Popup>
                        </Marker>
                        <Polyline
                            positions={[attack.attackerLoc, attack.targetLoc]}
                            color="#ff4444"
                            weight={2}
                            opacity={0.6}
                            dashArray="4, 10"
                            className="attack-path-line"
                        />
                    </div>
                ))}
            </MapContainer>

            <div style={{ position: 'absolute', top: 10, left: 10, zIndex: 1000, background: 'rgba(10, 15, 26, 0.7)', backdropFilter: 'blur(8px)', padding: '5px 10px', borderRadius: '4px', fontSize: '0.8rem', pointerEvents: 'none', border: '1px solid var(--border)' }}>
                <span style={{ color: 'var(--critical)', marginRight: '10px', textShadow: '0 0 8px var(--critical-glow)' }}>● Attack Origin</span>
                <span style={{ color: 'var(--accent)', textShadow: '0 0 8px var(--accent-glow)' }}>● Target</span>
            </div>
        </div>
    );
}
