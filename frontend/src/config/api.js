// API Configuration
export const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8001';

// API Endpoints
export const API_ENDPOINTS = {
  // Authentication
  LOGIN: `${API_BASE_URL}/auth/login`,
  REGISTER: `${API_BASE_URL}/auth/register`,
  
  // Documents
  DOCUMENTS: `${API_BASE_URL}/documents`,
  UPLOAD_DOCUMENT: `${API_BASE_URL}/upload_document`,
  DELETE_DOCUMENT: `${API_BASE_URL}/delete_document`,
  VIEW_DOCUMENT: `${API_BASE_URL}/view_document`,
  
  // Query
  PROCESS_QUERY: `${API_BASE_URL}/process_query`,
  HISTORY: `${API_BASE_URL}/query_history`,
  
  // Dashboard
  DASHBOARD_STATS: `${API_BASE_URL}/dashboard/stats`,
  
  // Test
  TEST_AUTH: `${API_BASE_URL}/test/auth`,
  
  // Profile
  PROFILE: `${API_BASE_URL}/profile`,
  UPDATE_PROFILE: `${API_BASE_URL}/update_profile`
};