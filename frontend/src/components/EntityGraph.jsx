import React, { useMemo, useState, useEffect, useRef } from 'react';
import ForceGraph2D from 'react-force-graph-2d';

export default function EntityGraph({ incidentId, alerts }) {
    const containerRef = useRef(null);
    const [dimensions, setDimensions] = useState({ width: 600, height: 400 });

    useEffect(() => {
        if (!containerRef.current) return;
        
        const resizeObserver = new ResizeObserver(entries => {
            for (let entry of entries) {
                const { width, height } = entry.contentRect;
                setDimensions({ width, height: height || 400 });
            }
        });

        resizeObserver.observe(containerRef.current);
        return () => resizeObserver.disconnect();
    }, []);

    const graphData = useMemo(() => {
        if (!alerts || alerts.length === 0) return { nodes: [], links: [] };

        const nodesMap = new Map();
        const links = [];

        // Add root incident node
        const rootId = `Incident-${incidentId}`;
        nodesMap.set(rootId, { id: rootId, label: `Incident #${incidentId}`, group: 'incident', val: 8 });

        alerts.forEach(alert => {
            const alertNodeId = `Alert-${alert.AlertTitle}-${Math.random()}`;

            nodesMap.set(alertNodeId, { id: alertNodeId, label: alert.AlertTitle, group: 'alert', val: 5 });
            links.push({ source: rootId, target: alertNodeId });

            if (alert.IpAddress) {
                const ipId = `IP-${alert.IpAddress}`;
                if (!nodesMap.has(ipId)) nodesMap.set(ipId, { id: ipId, label: alert.IpAddress, group: 'ip', val: 4 });
                links.push({ source: alertNodeId, target: ipId });
            }

            if (alert.AccountUpn) {
                const accountId = `User-${alert.AccountUpn}`;
                if (!nodesMap.has(accountId)) nodesMap.set(accountId, { id: accountId, label: alert.AccountUpn, group: 'user', val: 4 });
                links.push({ source: alertNodeId, target: accountId });
            }

            if (alert.DeviceName) {
                const deviceId = `Device-${alert.DeviceName}`;
                if (!nodesMap.has(deviceId)) nodesMap.set(deviceId, { id: deviceId, label: alert.DeviceName, group: 'device', val: 4 });
                links.push({ source: alertNodeId, target: deviceId });
            }
        });

        return {
            nodes: Array.from(nodesMap.values()),
            links
        };
    }, [incidentId, alerts]);

    const getColor = (node) => {
        switch (node.group) {
            case 'incident': return '#ff1f5a';
            case 'alert': return '#facc15';
            case 'ip': return '#0ea5e9';
            case 'user': return '#10b981';
            case 'device': return '#cbd5e1';
            default: return '#64748b';
        }
    };

    return (
        <div ref={containerRef} style={{ width: '100%', height: '500px', display: 'flex', flexDirection: 'column' }}>
            <div style={{ flex: 1, position: 'relative', overflow: 'hidden', borderRadius: '12px' }}>
                <ForceGraph2D
                    width={dimensions.width}
                    height={dimensions.height}
                    graphData={graphData}
                    nodeRelSize={5}
                    nodeColor={getColor}
                    nodeLabel="label"
                    linkColor={() => 'rgba(56, 189, 248, 0.4)'}
                    linkWidth={2}
                    backgroundColor="transparent"
                    d3AlphaDecay={0.02}
                    d3VelocityDecay={0.3}
                />
            </div>
            <div style={{ display: 'flex', gap: '20px', marginTop: '16px', fontSize: '0.75rem', fontWeight: '600', justifyContent: 'center', opacity: 0.8 }}>
                <span style={{ color: '#ff1f5a', display: 'flex', alignItems: 'center', gap: '4px' }}>● Incident</span>
                <span style={{ color: '#facc15', display: 'flex', alignItems: 'center', gap: '4px' }}>● Alert</span>
                <span style={{ color: '#0ea5e9', display: 'flex', alignItems: 'center', gap: '4px' }}>● IP</span>
                <span style={{ color: '#10b981', display: 'flex', alignItems: 'center', gap: '4px' }}>● User</span>
                <span style={{ color: '#cbd5e1', display: 'flex', alignItems: 'center', gap: '4px' }}>● Device</span>
            </div>
        </div>
    );
}
