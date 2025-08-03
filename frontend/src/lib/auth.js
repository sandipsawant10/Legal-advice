import { auth } from '../firebase';
import { onAuthStateChanged } from 'firebase/auth';

// Get current user's token (cached or fresh if needed)
export const getCurrentUserToken = async (forceRefresh = false) => {
  return new Promise((resolve, reject) => {
    const unsubscribe = onAuthStateChanged(auth, async (user) => {
      unsubscribe();
      if (user) {
        try {
          // Only force refresh if explicitly requested or token is near expiry
          const token = await user.getIdToken(forceRefresh);
          resolve(token);
        } catch (error) {
          reject(error);
        }
      } else {
        reject(new Error('User not authenticated'));
      }
    });
  });
};

// Make authenticated API request with smart token management
export const makeAuthenticatedRequest = async (url, options = {}) => {
  try {
    // First try with cached token
    let token = localStorage.getItem('token');
    
    // If no token in localStorage, get a fresh one
    if (!token) {
      token = await getCurrentUserToken();
      localStorage.setItem('token', token);
    }
    
    // Make request with token
    let response = await fetch(url, {
      ...options,
      headers: {
        ...options.headers,
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
      }
    });

    // If 401, try once more with fresh token
    if (response.status === 401) {
      console.log('Token expired, refreshing...');
      token = await getCurrentUserToken(true); // Force refresh
      localStorage.setItem('token', token);
      
      response = await fetch(url, {
        ...options,
        headers: {
          ...options.headers,
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });
      
      if (response.status === 401) {
        // Still unauthorized, redirect to login
        logout();
        throw new Error('Authentication failed');
      }
    }

    // Check if response is ok
    if (!response.ok) {
      const errorData = await response.json().catch(() => ({ detail: 'Request failed' }));
      throw new Error(errorData.detail || `HTTP ${response.status}: ${response.statusText}`);
    }

    // Parse and return response data
    const data = await response.json();
    return { ok: true, data };
  } catch (error) {
    if (error.message === 'Authentication failed') {
      throw error;
    }
    console.error('Request failed:', error);
    throw error;
  }
};

// Make authenticated file upload request with smart token management
export const makeAuthenticatedFileUpload = async (url, formData, options = {}) => {
  try {
    console.log('makeAuthenticatedFileUpload called with URL:', url);
    
    // First try with cached token
    let token = localStorage.getItem('token');
    
    // If no token in localStorage, get a fresh one
    if (!token) {
      token = await getCurrentUserToken();
      localStorage.setItem('token', token);
    }
    
    console.log('Got token, length:', token.length);
    console.log('Making fetch request...');
    
    // Make request with token (don't set Content-Type for FormData)
    let response = await fetch(url, {
      method: 'POST',
      ...options,
      headers: {
        ...options.headers,
        'Authorization': `Bearer ${token}`
        // Don't set Content-Type for FormData - browser will set it with boundary
      },
      body: formData
    });
    
    console.log('Response received:', response.status, response.statusText);

    // If 401, try once more with fresh token
    if (response.status === 401) {
      console.log('Token expired, refreshing for file upload...');
      token = await getCurrentUserToken(true); // Force refresh
      localStorage.setItem('token', token);
      
      response = await fetch(url, {
        method: 'POST',
        ...options,
        headers: {
          ...options.headers,
          'Authorization': `Bearer ${token}`
        },
        body: formData
      });
      
      if (response.status === 401) {
        // Still unauthorized, redirect to login
        logout();
        throw new Error('Authentication failed');
      }
    }

    return response;
  } catch (error) {
    if (error.message === 'Authentication failed') {
      throw error;
    }
    console.error('File upload failed:', error);
    throw error;
  }
};

// Check if user is authenticated and token is valid
export const isAuthenticated = () => {
  const user = localStorage.getItem('user');
  const token = localStorage.getItem('token');
  return user && token;
};

// Logout user
export const logout = () => {
  localStorage.removeItem('user');
  localStorage.removeItem('token');
  auth.signOut();
  window.location.href = '/login';
};