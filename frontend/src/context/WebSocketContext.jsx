import React, { createContext, useContext, useState, useEffect, useCallback, useRef } from 'react';

const WebSocketContext = createContext();

export const useWebSocket = () => {
    const context = useContext(WebSocketContext);
    if (!context) {
        throw new Error('useWebSocket must be used within a WebSocketProvider');
    }
    return context;
};

export const WebSocketProvider = ({ children }) => {
    const wsUrl = `${window.location.protocol === 'https:' ? 'wss:' : 'ws:'}//${window.location.host}/ws/stream`;

    const [latestAlert, setLatestAlert] = useState(null);
    const [latestIncidentUpdate, setLatestIncidentUpdate] = useState(null);
    const [statsUpdateTrigger, setStatsUpdateTrigger] = useState(0);
    const [agentProgressEvents, setAgentProgressEvents] = useState([]);
    
    // Notifications State
    const [notifications, setNotifications] = useState([]);
    const [latestNotification, setLatestNotification] = useState(null);
    const [notificationStats, setNotificationStats] = useState({ total: 0, unread: 0, critical: 0, p1_count: 0 });

    const wsRef = useRef(null);

    // Initial Fetch of Notifications & Stats
    const fetchNotifications = useCallback(async () => {
        try {
            const res = await fetch('/notifications');
            if (res.ok) {
                const data = await res.json();
                setNotifications(data.notifications || []);
            }
            const statsRes = await fetch('/notifications/stats');
            if (statsRes.ok) {
                const statsData = await statsRes.json();
                setNotificationStats(statsData);
            }
        } catch (err) {
            console.error('Failed to fetch initial notifications:', err);
        }
    }, []);

    useEffect(() => {
        fetchNotifications();
    }, [fetchNotifications]);

    // Derived unread count
    const unreadCount = notifications.filter(n => !n.read).length;

    // Actions
    const markAsRead = async (notificationIds = null) => {
        try {
            await fetch('/notifications/mark-read', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ notification_ids: notificationIds })
            });
            setNotifications(prev => prev.map(n => {
                if (notificationIds === null || notificationIds.includes(n.id)) {
                    return { ...n, read: true };
                }
                return n;
            }));
            fetchNotifications();
        } catch (err) {
            console.error('Failed to mark notifications read:', err);
        }
    };

    const markAllAsRead = () => markAsRead(null);

    const deleteNotification = async (notificationId) => {
        try {
            const res = await fetch(`/notifications/${notificationId}`, { method: 'DELETE' });
            if (res.ok) {
                setNotifications(prev => prev.filter(n => n.id !== notificationId));
                fetchNotifications();
            }
        } catch (err) {
            console.error('Failed to delete notification:', err);
        }
    };

    const clearAllNotifications = async () => {
        try {
            const res = await fetch('/notifications', { method: 'DELETE' });
            if (res.ok) {
                setNotifications([]);
                fetchNotifications();
            }
        } catch (err) {
            console.error('Failed to clear notifications:', err);
        }
    };

    const clearLatestNotification = () => setLatestNotification(null);

    // WebSocket Manager
    const connect = useCallback(() => {
        if (wsRef.current?.readyState === WebSocket.OPEN) return;

        const ws = new WebSocket(wsUrl);

        ws.onopen = () => console.log('WebSocket Connected to SOC Stream (Centralized Provider)');

        ws.onmessage = (event) => {
            try {
                const data = JSON.parse(event.data);

                if (data.type === 'NEW_ALERT') {
                    setLatestAlert(data.alert);
                    setLatestIncidentUpdate(data.incident_update);
                    setStatsUpdateTrigger(prev => prev + 1);

                    if (data.notification) {
                        const newNotif = data.notification;
                        setNotifications(prev => [newNotif, ...prev.filter(n => n.id !== newNotif.id)]);
                        setLatestNotification(newNotif);
                        setNotificationStats(prev => ({
                            ...prev,
                            total: prev.total + 1,
                            unread: prev.unread + 1,
                            critical: newNotif.severity === 'CRITICAL' ? prev.critical + 1 : prev.critical,
                            p1_count: newNotif.priority === 'P1' ? prev.p1_count + 1 : prev.p1_count
                        }));
                    }
                }

                if (data.type === 'NEW_NOTIFICATION' && data.notification) {
                    const newNotif = data.notification;
                    setNotifications(prev => [newNotif, ...prev.filter(n => n.id !== newNotif.id)]);
                    setLatestNotification(newNotif);
                    setNotificationStats(prev => ({
                        ...prev,
                        total: prev.total + 1,
                        unread: prev.unread + 1,
                        critical: newNotif.severity === 'CRITICAL' ? prev.critical + 1 : prev.critical,
                        p1_count: newNotif.priority === 'P1' ? prev.p1_count + 1 : prev.p1_count
                    }));
                }

                if (data.type === 'AGENT_PROGRESS') {
                    setAgentProgressEvents(prev => [
                        ...prev.slice(-50),
                        data,
                    ]);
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
    }, [wsUrl]);

    useEffect(() => {
        connect();
        return () => {
            if (wsRef.current) {
                wsRef.current.close();
            }
        };
    }, [connect]);

    const getAgentStatuses = (incidentId) => {
        const statusMap = {};
        for (const evt of agentProgressEvents) {
            if (evt.incident_id === incidentId) {
                statusMap[evt.agent] = evt.status;
            }
        }
        return statusMap;
    };

    const value = {
        latestAlert,
        latestIncidentUpdate,
        statsUpdateTrigger,
        agentProgressEvents,
        getAgentStatuses,
        notifications,
        unreadCount,
        latestNotification,
        notificationStats,
        clearLatestNotification,
        markAsRead,
        markAllAsRead,
        deleteNotification,
        clearAllNotifications,
        fetchNotifications,
    };

    return (
        <WebSocketContext.Provider value={value}>
            {children}
        </WebSocketContext.Provider>
    );
};
