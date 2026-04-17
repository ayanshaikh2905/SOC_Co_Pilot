import React, { createContext, useContext, useState, useEffect } from 'react';

const AuthContext = createContext();

export const useAuth = () => {
  return useContext(AuthContext);
};

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  
  // Strict Session Management:
  // 1. Clear any legacy persistent tokens immediately.
  // 2. Only use sessionStorage for the current tab.
  const initialToken = (() => {
    localStorage.removeItem('token'); 
    return sessionStorage.getItem('token');
  })();

  const [token, setToken] = useState(initialToken);
  const [loading, setLoading] = useState(true);

  // Authenticate via Google ID Token
  const login = async (credential) => {
    try {
      const response = await fetch('/auth/google', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ credential }),
      });

      if (!response.ok) {
        throw new Error('Failed to authenticate with Google');
      }

      const data = await response.json();
      setToken(data.token);
      setUser(data.user);
      sessionStorage.setItem('token', data.token);
      return data.user;
    } catch (error) {
      console.error("Login error:", error);
      throw error;
    }
  };

  const logout = () => {
    setToken(null);
    setUser(null);
    sessionStorage.removeItem('token');
    localStorage.removeItem('token'); // Just in case any legacy token exists
  };

  // Validate the token on mount
  useEffect(() => {
    const fetchCurrentUser = async () => {
      if (!token) {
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
          // Token is invalid/expired
          logout();
        }
      } catch (error) {
        console.error("Auth validation error:", error);
        logout();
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
