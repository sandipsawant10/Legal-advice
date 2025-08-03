# InsureBuddy Backend - Firebase Integration

## Overview
The backend has been updated to use Firebase Realtime Database and Firebase Storage instead of Firestore. This provides better real-time capabilities and simplified data structure management.

## Key Changes

### 1. Database Migration
- **From**: Firestore (document-based NoSQL)
- **To**: Firebase Realtime Database (JSON tree structure)
- **Benefits**: Real-time synchronization, simpler queries, better performance for read-heavy operations

### 2. Storage Integration
- **Added**: Firebase Storage for document file storage
- **Features**: Secure file uploads, public URLs, automatic cleanup

### 3. Authentication Improvements
- Enhanced token validation and error handling
- Better logging for debugging authentication issues
- Graceful fallback for missing Firebase configuration

## Setup Instructions

### 1. Firebase Configuration
Create a Firebase project and obtain your service account credentials:

1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Create a new project or select existing one
3. Go to Project Settings > Service Accounts
4. Generate a new private key
5. Save the JSON file as `firebase-service-account.json` in the backend directory

### 2. Firebase Services Setup
Enable the following services in your Firebase project:
- **Realtime Database**: Create a database in test mode
- **Storage**: Create a storage bucket
- **Authentication**: Enable Email/Password authentication

### 3. Environment Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Start the server
python main.py
```

### 4. Configuration Files
The backend supports multiple configuration methods:
- `firebase-service-account.json` (production)
- `firebase-config.json` (development)
- Default initialization (fallback)

## API Endpoints

### Authentication
- `POST /register` - User registration
- `POST /login` - User login

### Documents
- `POST /upload_document` - Upload PDF documents
- `GET /documents` - Get user documents
- `DELETE /delete_document` - Delete documents

### Queries
- `POST /process_query` - Process user queries
- `GET /history` - Get query history

### Profile
- `GET /profile` - Get user profile
- `PUT /update_profile` - Update user profile

### Health
- `GET /health` - Health check endpoint

## Data Structure

### Realtime Database Structure
```json
{
  "users": {
    "user_id": {
      "name": "User Name",
      "email": "user@example.com",
      "phone": "1234567890",
      "created_at": "2024-01-01T00:00:00",
      "updated_at": "2024-01-01T00:00:00",
      "documents": {
        "doc_name": {
          "doc_name": "Document Name",
          "sections": [...],
          "file_url": "https://storage.googleapis.com/...",
          "timestamp": "2024-01-01T00:00:00"
        }
      },
      "queries": {
        "query_id": {
          "query": "User query",
          "doc_name": "Document Name",
          "response": {...},
          "timestamp": "2024-01-01T00:00:00"
        }
      }
    }
  }
}
```

### Storage Structure
```
documents/
  user_id/
    document_name.pdf
```

## Error Handling
- Comprehensive error logging
- Graceful fallbacks for missing services
- Detailed error messages for debugging
- Authentication token validation

## Security Features
- Firebase Admin SDK for secure server-side operations
- Token-based authentication
- User data isolation
- Secure file upload and storage

## Development Notes
- The server runs on port 8001
- CORS is configured for frontend at localhost:3000
- Supports both development and production configurations
- Automatic cleanup of temporary files
- Comprehensive logging for debugging

## Troubleshooting

### Common Issues
1. **Firebase not initialized**: Check if service account file exists
2. **Authentication errors**: Verify token format and expiration
3. **Database connection errors**: Check Firebase project configuration
4. **Storage upload errors**: Verify storage bucket permissions

### Logs
Check the console output for detailed error messages and Firebase initialization status.