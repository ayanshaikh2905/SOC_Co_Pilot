import React, { useState } from 'react';
import { 
  Database, Monitor, Search, Brain, Cloud, Layout, ShieldAlert,
  ChevronDown, ChevronUp, Layers, Code, Zap, Key
} from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

// Expanded architecture specifics directly matching the codebase
const ARCH_DATA = [
  {
    id: 'generator',
    layer: 'DATA LAYER',
    layerColor: '#3b82f6',
    title: 'Log Generator (Simulator)',
    icon: <Monitor size={28} />,
    desc: 'Simulates real-time security events e.g. login attempts, suspicious activities, etc.',
    details: [
      { label: 'File', value: 'engine/generator.py' },
      { label: 'Mechanics', value: 'Asynchronous event loop simulating realistic SOC traffic.' },
      { label: 'Scenarios', value: 'Brute Force, Lateral Movement, Ransomware, Token Theft' },
      { label: 'Mix', value: 'Maintains a 70% background noise to 30% active attack ratio.' },
      { label: 'Templates', value: 'Utilizes 10 base MITRE ATT&CK signature templates.' }
    ],
    arrowColor: '#f59e0b'
  },
  {
    id: 'ingestion',
    layer: 'DATA LAYER',
    layerColor: 'hidden', // Hide pill on second item
    title: 'Data Ingestion & Processing',
    icon: <Database size={28} />,
    desc: 'Parses and structure incoming logs into standardized formats.',
    details: [
      { label: 'File', value: 'engine/ingestor.py' },
      { label: 'Validation', value: 'Enforces strict schema using Pydantic Validation.' },
      { label: 'Normalization', value: 'Formats IP Addresses, UPNs, and Country Codes.' },
      { label: 'Resilience', value: 'Gracefully drops malformed Pandas dataframe rows to prevent pipeline crashes.' }
    ],
    arrowColor: '#f59e0b'
  },
  {
    id: 'detection',
    layer: 'DETECTION LAYER',
    layerColor: '#f59e0b',
    title: 'Detection & Correlation Engine',
    icon: <Search size={28} />,
    desc: 'Rule-based logic (e.g., multi-IP activity, geoanomaly, cross-device access) to detect suspicious behavior.',
    details: [
      { label: 'File', value: 'engine/correlator.py & engine/detector.py' },
      { label: 'Correlation', value: 'Groups individual Alerts into unified Incident objects based on IncidentId.' },
      { label: 'Rules', value: 'Evaluates HIGH_SUSPICION, MULTI_IP, CROSS_DEVICE_ACCOUNT, GEO_ANOMALY, and HIGH_RISK_MITRE.' },
      { label: 'Output', value: 'Yields a `FlaggedIncident` with prioritized severity labels.' }
    ],
    arrowColor: '#8b5cf6'
  },
  {
    id: 'ai',
    layer: 'AI LAYER',
    layerColor: '#6366f1',
    title: 'ML Model (XGBoost)',
    icon: <Brain size={28} />,
    desc: 'Classifies incidents into category and likelihood (True Positive, False Positive, etc.)',
    details: [
      { label: 'File', value: 'engine/ml_engine.py' },
      { label: 'Model', value: 'Serialized scikit-learn XGBoost classifier.' },
      { label: 'Features', value: 'Extracts temporal features, categories, and one-hot encoded MITRE techniques.' },
      { label: 'Performance', value: 'Uses NumPy pre-mapped arrays for sub-millisecond inference latency.' }
    ],
    arrowColor: '#3b82f6'
  },
  {
    id: 'websockets',
    layer: 'PRESENTATION LAYER',
    layerColor: '#3b82f6',
    title: 'WebSocket Server',
    icon: <Cloud size={28} />,
    desc: 'Streams live alerts and updates.',
    details: [
      { label: 'File', value: 'api/routers/ws.py & api/state.py' },
      { label: 'Gateway', value: 'FastAPI routing enabling full-duplex communication.' },
      { label: 'Orchestration', value: 'Manages a global in-memory state buffer linking the backend generator to UI.' },
      { label: 'Broadcasting', value: 'Pushes correlated `FlaggedIncident` payloads to all connected clients.' }
    ],
    arrowColor: '#14b8a6'
  },
  {
    id: 'auth',
    layer: 'SECURITY LAYER',
    layerColor: '#14b8a6',
    title: 'Authentication & Session Control',
    icon: <Key size={28} />,
    desc: 'Google OAuth 2.0 integration for secure analyst access to the portal.',
    details: [
      { label: 'File', value: 'api/routers/auth.py & AuthContext.jsx' },
      { label: 'Provider', value: 'Google Identity Services (GSI) One Tap Client' },
      { label: 'Validation', value: 'Token signatures verified via google-auth library' },
      { label: 'Sessions', value: 'Stateless backend JSON Web Tokens (JWT) via PyJWT' },
      { label: 'Routing', value: 'React ProtectedRoutes restrict unverified access' }
    ],
    arrowColor: '#3b82f6'
  },
  {
    id: 'dashboard',
    layer: 'PRESENTATION LAYER',
    layerColor: '#3b82f6',
    title: 'React Dashboard (UI + Chat)',
    icon: <Layout size={28} />,
    desc: 'Displays incidents, alerts, CTI mappings, and interactive chat interface.',
    details: [
      { label: 'Framework', value: 'Vite + React 19 + Lucide Icons + Framer Motion' },
      { label: 'Modules', value: 'Dashboard KPIs, Incident Timeline, 2D Entity Graphs.' },
      { label: 'Threat Intel', value: 'Leaflet-based active global attack map visualization.' },
      { label: 'AI Analyst', value: 'Streaming Ollama interface for immediate log summarization and QA.' }
    ],
    arrowColor: null
  }
];

// Reusable Component for Each Card
const ArchBlock = ({ item }) => {
  const [isExpanded, setIsExpanded] = useState(false);

  return (
    <div className="arch-row">
      <div className="arch-layer-col">
        <div 
          className="arch-layer-pill" 
          style={{ 
            background: item.layerColor === 'hidden' ? 'transparent' : item.layerColor,
            color: item.layerColor === 'hidden' ? 'transparent' : '#fff',
            boxShadow: item.layerColor === 'hidden' ? 'none' : ''
          }}
        >
          {item.layer}
        </div>
      </div>
      <div className="arch-card-col">
        <div className="arch-card" onClick={() => setIsExpanded(!isExpanded)}>
          <div className="arch-card-icon-wrapper" style={{ color: item.layerColor === 'hidden' ? '#3b82f6' : item.layerColor }}>
            {item.icon}
          </div>
          <div className="arch-card-content">
            <h3 className="arch-card-title">{item.title}</h3>
            <p className="arch-card-desc">{item.desc}</p>
            
            <AnimatePresence>
              {isExpanded && (
                <motion.div 
                  initial={{ height: 0, opacity: 0 }}
                  animate={{ height: 'auto', opacity: 1 }}
                  exit={{ height: 0, opacity: 0 }}
                  transition={{ duration: 0.3 }}
                  style={{ overflow: 'hidden' }}
                >
                  <div className="arch-expanded-details">
                    <div className="arch-detail-divider" />
                    {item.details.map((detail, idx) => (
                      <div className="arch-detail-item" key={idx}>
                        <span className="arch-detail-label">
                          {detail.label === 'File' ? <Code size={12}/> : <Zap size={12}/>}
                          {detail.label}:
                        </span>
                        <span className="arch-detail-value">{detail.value}</span>
                      </div>
                    ))}
                  </div>
                </motion.div>
              )}
            </AnimatePresence>
          </div>
          
          <div className="arch-card-toggle">
            {isExpanded ? <ChevronUp size={20} /> : <ChevronDown size={20} />}
          </div>
        </div>
        
        {item.arrowColor && (
          <div className="arch-arrow-wrapper">
            <div className="arch-arrow-stem" style={{ background: item.arrowColor }}></div>
            <div className="arch-arrow-head" style={{ borderTopColor: item.arrowColor }}></div>
          </div>
        )}
      </div>
    </div>
  );
};

export default function ArchitecturePage() {
  return (
    <div className="arch-container">
      <style>{`
        .arch-container {
          min-height: 100vh;
          width: 100%;
          background: #0f172a; /* Dark theme background matching the project */
          color: #f8fafc;
          font-family: 'Inter', system-ui, sans-serif;
          padding: 40px 20px;
          display: flex;
          flex-direction: column;
          align-items: center;
        }

        /* Ambient background glow */
        .arch-container::before {
          content: "";
          position: absolute;
          top: 0; left: 0; right: 0;
          height: 600px;
          background: radial-gradient(circle at 50% -20%, rgba(56, 189, 248, 0.15) 0%, rgba(15, 23, 42, 0) 70%);
          pointer-events: none;
        }

        .arch-title-wrapper {
          text-align: center;
          margin-bottom: 50px;
          max-width: 800px;
          z-index: 10;
        }

        .arch-title {
          font-size: 2.5rem;
          font-weight: 800;
          color: #f8fafc; 
          margin: 0 0 12px 0;
          background: linear-gradient(135deg, #38bdf8, #818cf8, #a855f7);
          -webkit-background-clip: text;
          -webkit-text-fill-color: transparent;
        }

        .arch-subtitle {
          font-size: 1.1rem;
          color: #94a3b8;
          line-height: 1.6;
          margin: 0;
        }

        .arch-main-panel {
          background: #1e293b; /* Dark theme card background */
          border-radius: 16px;
          box-shadow: 0 20px 40px -15px rgba(0, 0, 0, 0.5);
          padding: 40px;
          width: 100%;
          max-width: 950px;
          border: 1px solid #334155;
          z-index: 10;
        }

        .arch-row {
          display: grid;
          grid-template-columns: 180px 1fr;
          gap: 30px;
          margin-bottom: 0px;
        }

        .arch-layer-col {
          display: flex;
          justify-content: flex-start;
          align-items: flex-start;
          padding-top: 24px;
        }

        .arch-layer-pill {
          padding: 8px 16px;
          font-size: 0.85rem;
          font-weight: 700;
          letter-spacing: 0.05em;
          border-radius: 4px;
          min-width: 160px;
          text-align: center;
          text-transform: uppercase;
          box-shadow: inset 0 2px 4px rgba(255,255,255,0.1);
        }

        .arch-card-col {
          display: flex;
          flex-direction: column;
          align-items: center;
          width: 100%;
        }

        .arch-card {
          background: #0f172a; 
          border-radius: 12px;
          border: 1px solid #334155;
          padding: 24px;
          display: flex;
          gap: 20px;
          width: 100%;
          align-items: flex-start;
          transition: all 0.2s ease;
          cursor: pointer;
        }

        .arch-card:hover {
          background: #1e293b;
          border-color: #475569;
          transform: translateY(-2px);
          box-shadow: 0 10px 25px rgba(0,0,0,0.3);
        }

        .arch-card-icon-wrapper {
          flex-shrink: 0;
          width: 52px;
          height: 52px;
          border-radius: 10px;
          display: flex;
          align-items: center;
          justify-content: center;
          background: rgba(255, 255, 255, 0.05); /* Subtle dark mode highlight */
          border: 1px solid rgba(255, 255, 255, 0.05);
        }

        .arch-card-content {
          display: flex;
          flex-direction: column;
          flex: 1;
        }

        .arch-card-title {
          font-size: 1.15rem;
          font-weight: 700;
          color: #f1f5f9;
          margin: 0 0 6px 0;
        }

        .arch-card-desc {
          font-size: 0.95rem;
          color: #94a3b8;
          line-height: 1.5;
          margin: 0;
        }

        .arch-card-toggle {
          display: flex;
          align-items: center;
          justify-content: center;
          color: #64748b;
          height: 52px; /* Center with icon */
          transition: color 0.2s ease;
        }

        .arch-card:hover .arch-card-toggle {
          color: #cbd5e1;
        }

        .arch-expanded-details {
          margin-top: 16px;
          display: flex;
          flex-direction: column;
          gap: 10px;
        }

        .arch-detail-divider {
          height: 1px;
          background: #334155;
          margin-bottom: 8px;
        }

        .arch-detail-item {
          display: flex;
          align-items: flex-start;
          font-size: 0.85rem;
          line-height: 1.5;
        }

        .arch-detail-label {
          display: flex;
          align-items: center;
          gap: 6px;
          color: #cbd5e1;
          font-weight: 600;
          min-width: 110px;
          flex-shrink: 0;
        }

        .arch-detail-value {
          color: #94a3b8;
        }

        .arch-arrow-wrapper {
          display: flex;
          flex-direction: column;
          align-items: center;
          width: 100%;
          padding: 8px 0;
        }

        .arch-arrow-stem {
          width: 6px;
          height: 24px;
        }

        .arch-arrow-head {
          width: 0;
          height: 0;
          border-left: 10px solid transparent;
          border-right: 10px solid transparent;
          border-top: 14px solid;
        }

        @media (max-width: 768px) {
          .arch-row {
            grid-template-columns: 1fr;
            gap: 10px;
          }
          .arch-layer-col {
            padding-top: 0;
          }
          .arch-layer-pill {
            width: 100%;
          }
          .arch-card {
            padding: 16px;
          }
        }
      `}</style>

      <div className="arch-title-wrapper">
        <h1 className="arch-title">SOC Co-Pilot System Architecture</h1>
        <p className="arch-subtitle">
          Layered architecture combining real-time log simulation, detection,
          machine learning, and AI-assisted analysis.
        </p>
      </div>

      <motion.div 
        className="arch-main-panel"
        initial={{ opacity: 0, y: 30 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6 }}
      >
        {ARCH_DATA.map((item) => (
          <ArchBlock key={item.id} item={item} />
        ))}
      </motion.div>
    </div>
  );
}
