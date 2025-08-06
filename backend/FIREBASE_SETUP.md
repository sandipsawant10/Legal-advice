# Firebase Credentials Setup

## Important Security Notice
Never commit actual Firebase credentials to version control!

## Setup Instructions

1. **Get your Firebase Service Account Key:**
   - Go to Firebase Console → Project Settings → Service Accounts
   - Click "Generate New Private Key"
   - Download the JSON file

2. **Setup for Development:**
   ```bash
   # Copy the template
   cp firebase_credentials_template.json firebase_credentials.json
   
   # Replace placeholder values with your actual credentials
   # Edit firebase_credentials.json with your real values
   ```

3. **Template File Purpose:**
   - `firebase_credentials_template.json` - Contains placeholder values for reference
   - `firebase_credentials.json` - Your actual credentials (gitignored)

## Security Best Practices

- ✅ `firebase_credentials.json` is in `.gitignore`
- ✅ Template file contains only placeholders
- ❌ Never commit real credentials
- ❌ Never share credentials in chat/email

## Environment Variables Alternative

For production deployment, consider using environment variables:

```bash
export FIREBASE_PROJECT_ID="your-project-id"
export FIREBASE_PRIVATE_KEY="your-private-key"
export FIREBASE_CLIENT_EMAIL="your-client-email"
# ... other vars
```

## Troubleshooting

If you get authentication errors:
1. Verify your `firebase_credentials.json` has real values (not placeholders)
2. Check that the service account has the necessary permissions
3. Ensure the project ID matches your Firebase project
