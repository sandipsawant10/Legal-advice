import { auth } from '../firebase';
import { onAuthStateChanged } from 'firebase/auth';

// Get current user's token (cached or fresh if needed)
export const getCurrentUserToken = async (forceRefresh = false, retryCount = 0) => {
  return new Promise((resolve, reject) => {
    const unsubscribe = onAuthStateChanged(auth, async (user) => {
      unsubscribe();
      if (user) {
        try {
          console.log('Getting token for user:', user.uid, 'forceRefresh:', forceRefresh, 'retry:', retryCount);
          
          // Add a small delay before getting token to ensure user is fully authenticated
          if (retryCount === 0) {
            await new Promise(resolve => setTimeout(resolve, 1000));
          }
          
          const token = await user.getIdToken(forceRefresh);
          console.log('Token obtained successfully, length:', token.length);
          resolve(token);
        } catch (error) {
          console.error('Error getting token:', error);
          
          // If this is a JWT signature error and we haven't retried yet, try once more with force refresh
          if (error.message && error.message.includes('Invalid JWT Signature') && retryCount < 2) {
            console.log('JWT signature error, retrying with force refresh...');
            setTimeout(async () => {
              try {
                const retryToken = await getCurrentUserToken(true, retryCount + 1);
                resolve(retryToken);
              } catch (retryError) {
                reject(retryError);
              }
            }, 1000 * (retryCount + 1)); // Exponential backoff
            return;
          }
          
          reject(error);
        }
      } else {
        console.log('No user authenticated');
        reject(new Error('User not authenticated'));
      }
    });
  });
};

// Make authenticated API request with smart token management
export const makeAuthenticatedRequest = async (url, options = {}, retryCount = 0) => {
  try {
    console.log('🔍 AUTH - Making authenticated request to:', url);
    
    // Always get a fresh token to avoid stale token issues
    let token;
    try {
      token = await getCurrentUserToken(false);
      console.log('🔍 AUTH - Token obtained, length:', token.length);
    } catch (tokenError) {
      console.error('🔍 AUTH - Token retrieval failed:', tokenError);
      // If token retrieval fails with JWT signature error, try force refresh
      if (tokenError.message && tokenError.message.includes('Invalid JWT Signature') && retryCount < 1) {
        console.log('Token retrieval failed with JWT error, retrying with force refresh...');
        await new Promise(resolve => setTimeout(resolve, 1000));
        return makeAuthenticatedRequest(url, options, retryCount + 1);
      }
      throw tokenError;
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

    console.log('🔍 AUTH - Response status:', response.status);
    console.log('🔍 AUTH - Response ok:', response.ok);

    // If 401, try once more with force refreshed token
    if (response.status === 401) {
      console.log('Token expired, refreshing...');
      token = await getCurrentUserToken(true); // Force refresh
      
      response = await fetch(url, {
        ...options,
        headers: {
          ...options.headers,
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });
      
      if (response.status === 401) {
        // Still unauthorized, don't auto-redirect to allow page to handle error
        logout(false);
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
    
    // Always get a fresh token to avoid stale token issues
    let token = await getCurrentUserToken(false);
    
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
        // Still unauthorized, don't auto-redirect to allow page to handle error
        logout(false);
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

// Check if user is authenticated
export const isAuthenticated = () => {
  const user = localStorage.getItem('user');
  return user && auth.currentUser;
};

// Clear cached authentication data
export const clearAuthCache = () => {
  localStorage.removeItem('user');
  localStorage.removeItem('token'); // Remove any old cached tokens
  console.log('Authentication cache cleared');
};

// Logout user
export const logout = (autoRedirect = true) => {
  clearAuthCache();
  auth.signOut();
  if (autoRedirect) {
    window.location.href = '/login';
  }
};