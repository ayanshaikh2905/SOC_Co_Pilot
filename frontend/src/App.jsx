import React, { useEffect } from 'react';
import { Routes, Route, useLocation } from 'react-router-dom';
import Sidebar from './components/Sidebar';
import Dashboard from './pages/Dashboard';
import IncidentDetail from './pages/IncidentDetail';
import LandingPage from './pages/LandingPage';
import LogsPage from './pages/LogsPage';
import ThreatsPage from './pages/ThreatsPage';
import SettingsPage from './pages/SettingsPage';
import MitrePage from './pages/MitrePage';
import NotificationsPage from './pages/NotificationsPage';
import ProtectedRoute from './components/ProtectedRoute';
import NotificationsToast from './components/NotificationsToast';

export default function App() {
  const location = useLocation();
  const isLanding = location.pathname === '/';

  useEffect(() => {
    const theme = localStorage.getItem('theme');
    if (theme === 'light') {
      document.body.classList.add('light-theme');
    } else {
      document.body.classList.remove('light-theme');
    }
  }, []);

  return (
    <div className="app-container">
      {!isLanding && <Sidebar />}
      
      <main className={isLanding ? 'landing-content' : 'main-content'}>
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route path="/dashboard" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
          <Route path="/incident/:incidentId" element={<ProtectedRoute><IncidentDetail /></ProtectedRoute>} />
          <Route path="/logs" element={<ProtectedRoute><LogsPage /></ProtectedRoute>} />
          <Route path="/notifications" element={<ProtectedRoute><NotificationsPage /></ProtectedRoute>} />
          <Route path="/threats" element={<ProtectedRoute><ThreatsPage /></ProtectedRoute>} />
          <Route path="/settings" element={<ProtectedRoute><SettingsPage /></ProtectedRoute>} />
          <Route path="/mitre" element={<ProtectedRoute><MitrePage /></ProtectedRoute>} />
        </Routes>
      </main>

      {!isLanding && <NotificationsToast />}
    </div>
  );
}
