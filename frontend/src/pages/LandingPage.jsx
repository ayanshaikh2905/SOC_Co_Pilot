import React, { useEffect, useRef } from 'react';
import { motion } from 'framer-motion';
import { useNavigate } from 'react-router-dom';
import { Shield, Zap, Target, Cpu, ArrowRight } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

const LandingPage = () => {
  const { login, isAuthenticated } = useAuth();
  const navigate = useNavigate();
  const googleBtnRef = useRef(null);

  // If already authenticated, redirect to dashboard
  useEffect(() => {
    if (isAuthenticated) {
      navigate('/dashboard');
    }
  }, [isAuthenticated, navigate]);

  useEffect(() => {
    // Load the GSI script
    const loadGsiScript = () => {
      if (document.getElementById('gsi-script')) {
        renderButton();
        return;
      }
      
      const script = document.createElement('script');
      script.src = 'https://accounts.google.com/gsi/client';
      script.id = 'gsi-script';
      script.async = true;
      script.defer = true;
      script.onload = renderButton;
      document.body.appendChild(script);
    };

    const renderButton = () => {
      const clientId = import.meta.env.VITE_GOOGLE_CLIENT_ID;
      
      if (!clientId) {
        console.error("VITE_GOOGLE_CLIENT_ID is not defined in .env");
        return;
      }

      if (window.google?.accounts?.id && googleBtnRef.current) {
        window.google.accounts.id.initialize({
          client_id: clientId,
          callback: async (response) => {
            try {
              await login(response.credential);
              navigate('/dashboard');
            } catch (error) {
              console.error("Sign-in error", error);
            }
          },
        });

        window.google.accounts.id.renderButton(
          googleBtnRef.current,
          { theme: 'outline', size: 'large', type: 'standard', shape: 'pill' }
        );
      }
    };

    loadGsiScript();
  }, [login, navigate]);

  return (
    <div className="landing-wrap" style={{ 
      minHeight: '100vh', 
      display: 'flex', 
      flexDirection: 'column',
      justifyContent: 'center',
      alignItems: 'center',
      padding: '40px',
      background: 'radial-gradient(circle at 50% 50%, #0a0c14 0%, #020408 100%)',
      overflow: 'hidden',
      position: 'relative'
    }}>
      {/* Background Particles Decoration */}
      <div style={{ position: 'absolute', top: 0, left: 0, right: 0, bottom: 0, pointerEvents: 'none', opacity: 0.1 }}>
        {[...Array(20)].map((_, i) => (
          <motion.div
            key={i}
            initial={{ opacity: 0, scale: 0 }}
            animate={{ opacity: [0, 1, 0], scale: [0, 1, 0], x: Math.random() * 2000, y: Math.random() * 1000 }}
            transition={{ duration: 10 + Math.random() * 10, repeat: Infinity }}
            style={{ 
              position: 'absolute', 
              width: '2px', 
              height: '2px', 
              background: '#38bdf8', 
              borderRadius: '50%',
              boxShadow: '0 0 10px #38bdf8' 
            }}
          />
        ))}
      </div>

      <motion.div 
        initial={{ opacity: 0, y: 30 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8 }}
        style={{ textAlign: 'center', zIndex: 1, maxWidth: '800px' }}
      >

        <h1 style={{ 
          fontSize: '4.5rem', 
          fontWeight: '800', 
          lineHeight: '1.1', 
          marginBottom: '24px' 
        }} className="text-gradient">
          AI-Augmented Security <br /> Orchestration Center
        </h1>

        <p style={{ 
          fontSize: '1.25rem', 
          color: 'var(--text-body)', 
          marginBottom: '40px',
          lineHeight: '1.6'
        }}>
          Experience the future of SOC operations. Predictive ML grading, 
          AI-driven scenario modeling, and real-time threat intelligence 
          unified in a single, high-performance workspace.
        </p>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '16px', alignItems: 'center', justifyContent: 'center', marginTop: '20px' }}>
          <div ref={googleBtnRef} style={{ height: '44px' }}></div>
          <button 
            onClick={async () => {
              try {
                await login("dev-credential");
                navigate('/dashboard');
              } catch (e) {
                console.error(e);
              }
            }}
            className="btn-secondary"
            style={{ 
              padding: '10px 24px', 
              fontSize: '0.9rem', 
              fontWeight: '600',
              borderRadius: '24px',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: '8px'
            }}
          >
            <span>Developer Access</span>
            <ArrowRight size={16} />
          </button>
        </div>
      </motion.div>

      {/* Feature Grid */}
      <motion.div 
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.5, duration: 1 }}
        style={{ 
          display: 'grid', 
          gridTemplateColumns: 'repeat(3, 1fr)', 
          gap: '24px', 
          marginTop: '80px',
          maxWidth: '1000px',
          width: '100%'
        }}
      >
        <FeatureCard 
          icon={<Cpu color="#38bdf8" />} 
          title="Predictive ML" 
          desc="Trained on GUIDE dataset for accurate incident grading." 
        />
        <FeatureCard 
          icon={<Shield color="#10b981" />} 
          title="AI Insights" 
          desc="LLM-assisted summaries and remediation workflows." 
        />
        <FeatureCard 
          icon={<Target color="#ef4444" />} 
          title="Threat Intel" 
          desc="Real-time MITRE mapping and scenario correlation." 
        />
      </motion.div>
    </div>
  );
};

const FeatureCard = ({ icon, title, desc }) => (
  <div className="glass-card" style={{ padding: '24px', textAlign: 'left' }}>
    <div style={{ marginBottom: '16px', background: 'rgba(255,255,255,0.05)', width: '40px', height: '40px', borderRadius: '8px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
      {icon}
    </div>
    <h3 style={{ color: 'var(--text-header)', marginBottom: '8px', fontSize: '1.1rem' }}>{title}</h3>
    <p style={{ color: 'var(--text-dim)', fontSize: '0.9rem', lineHeight: '1.5' }}>{desc}</p>
  </div>
);

export default LandingPage;
