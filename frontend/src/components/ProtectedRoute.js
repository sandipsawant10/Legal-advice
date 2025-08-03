<<<<<<< HEAD
import React, { useState, useEffect } from 'react';
import { Navigate } from 'react-router-dom';
import { onAuthStateChanged } from 'firebase/auth';
import { auth } from '../firebase';
import { isAuthenticated } from '../lib/auth';

const ProtectedRoute = ({ children }) => {
  const [loading, setLoading] = useState(true);
  const [authenticated, setAuthenticated] = useState(false);

  useEffect(() => {
    // First check localStorage for quick authentication
    const quickCheck = isAuthenticated();
    if (quickCheck) {
      setAuthenticated(true);
      setLoading(false);
      return;
    }

    // If no localStorage auth, check Firebase auth state
    const unsubscribe = onAuthStateChanged(auth, (user) => {
      if (user && isAuthenticated()) {
        setAuthenticated(true);
      } else {
        setAuthenticated(false);
      }
      setLoading(false);
    });

    return () => unsubscribe();
  }, []);

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading...</p>
        </div>
      </div>
    );
  }

  return authenticated ? children : <Navigate to="/login" replace />;
=======
import React from 'react';
import { Navigate } from 'react-router-dom';

const ProtectedRoute = ({ children }) => {
  const token = localStorage.getItem('token');
  
  if (!token) {
    return <Navigate to="/login" replace />;
  }

  return children;
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
};

export default ProtectedRoute;