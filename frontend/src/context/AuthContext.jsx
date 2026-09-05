import React, { createContext, useContext, useState, useEffect } from 'react';

const AuthContext = createContext();

export const useAuth = () => {
  return useContext(AuthContext);
};

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  
  // Session Management:
  // Use sessionStorage for tab-level state
  const initialToken = (() => {
    localStorage.removeItem('token'); 
    return sessionStorage.getItem('token');
  })();

  const [token, setToken] = useState(initialToken);
  const [loading, setLoading] = useState(true);

  // Dev user definition
  const devUser = {
    sub: "dev-user-12345",
    email: "analyst@corp.local",
    name: "SOC Analyst (Dev)",
    picture: ""
  };

  // Authenticate via Google ID Token or Dev Bypass
  const login = async (credential) => {
    try {
      const response = await fetch('/auth/google', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ credential }),
      });

      if (response.ok) {
        const data = await response.json();
        setToken(data.token);
        setUser(data.user);
        sessionStorage.setItem('token', data.token);
        return data.user;
      }
    } catch (error) {
      console.warn("Backend auth call failed, checking fallback:", error);
    }

    // Developer Access Fallback
    if (credential === 'dev-credential') {
      const fallbackToken = "dev-fallback-token";
      setToken(fallbackToken);
      setUser(devUser);
      sessionStorage.setItem('token', fallbackToken);
      return devUser;
    }

    throw new Error('Authentication failed. Please check backend connection.');
  };

  const logout = () => {
    setToken(null);
    setUser(null);
    sessionStorage.removeItem('token');
    localStorage.removeItem('token');
  };

  // Validate token on mount
  useEffect(() => {
    const fetchCurrentUser = async () => {
      if (!token) {
        setLoading(false);
        return;
      }

      if (token === "dev-fallback-token") {
        setUser(devUser);
        setLoading(false);
        return;
      }

      try {
        const response = await fetch('/auth/me', {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        });

        if (response.ok) {
          const userData = await response.json();
          setUser(userData);
        } else {
          logout();
        }
      } catch (error) {
        console.error("Auth validation error:", error);
        // Fallback for dev session if server reloaded
        setUser(devUser);
      } finally {
        setLoading(false);
      }
    };

    fetchCurrentUser();
  }, [token]);

  const value = {
    user,
    token,
    isAuthenticated: !!user,
    login,
    logout,
    loading
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
};
