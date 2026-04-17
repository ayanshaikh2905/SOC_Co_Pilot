import { useState, useEffect, useCallback, useRef } from 'react';

export function useWebSocket(url = 'ws://localhost:8000/ws/stream') {
    const [latestAlert, setLatestAlert] = useState(null);
    const [latestIncidentUpdate, setLatestIncidentUpdate] = useState(null);
    const [statsUpdateTrigger, setStatsUpdateTrigger] = useState(0);
    const wsRef = useRef(null);

    const connect = useCallback(() => {
        if (wsRef.current?.readyState === WebSocket.OPEN) return;

        const ws = new WebSocket(url);

        ws.onopen = () => console.log('WebSocket Connected to SOC Stream');

        ws.onmessage = (event) => {
            try {
                const data = JSON.parse(event.data);
                if (data.type === 'NEW_ALERT') {
                    setLatestAlert(data.alert);
                    setLatestIncidentUpdate(data.incident_update);
                    setStatsUpdateTrigger(prev => prev + 1);
                }
            } catch (err) {
                console.error('Failed to parse WS message:', err);
            }
        };

        ws.onclose = () => {
            console.log('WebSocket Disconnected. Reconnecting in 3s...');
            setTimeout(connect, 3000);
        };

        ws.onerror = (err) => console.error('WebSocket Error:', err);
        wsRef.current = ws;
    }, [url]);

    useEffect(() => {
        connect();
        return () => {
            if (wsRef.current) {
                wsRef.current.close();
            }
        };
    }, [connect]);

    return { latestAlert, latestIncidentUpdate, statsUpdateTrigger };
}
