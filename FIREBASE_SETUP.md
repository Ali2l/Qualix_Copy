# Firebase Setup Guide

This guide will help you set up Firebase for the Qualix application.

## Firebase Project Configuration

Your Firebase project details:
- **Project ID**: `qualix-app-54546`
- **Auth Domain**: `qualix-app-54546.firebaseapp.com`
- **Storage Bucket**: `qualix-app-54546.firebasestorage.app`

## Frontend Setup

1. Copy the environment file:
   ```bash
   cd frontend
   cp .env.example .env.local
   ```

2. The `.env.local` file should contain:
   ```env
   REACT_APP_FIREBASE_API_KEY=AIzaSyAy0KFmHrnCxalyZOrp7TqfG23nsED6-rU
   REACT_APP_FIREBASE_AUTH_DOMAIN=qualix-app-54546.firebaseapp.com
   REACT_APP_FIREBASE_PROJECT_ID=qualix-app-54546
   REACT_APP_FIREBASE_STORAGE_BUCKET=qualix-app-54546.firebasestorage.app
   REACT_APP_FIREBASE_MESSAGING_SENDER_ID=1073250873270
   REACT_APP_FIREBASE_APP_ID=1:1073250873270:web:a0edd7ce39e67124119b17
   REACT_APP_API_BASE_URL=http://localhost:8000
   ```

## Backend Setup

### Option 1: Production Setup (Recommended)

1. **Generate Service Account Key**:
   - Go to [Firebase Console](https://console.firebase.google.com/)
   - Select your project: `qualix-app-54546`
   - Go to Project Settings → Service Accounts
   - Click "Generate new private key"
   - Save the JSON file as `backend/firebase-service-account.json`

2. **Set Environment Variables**:
   ```bash
   cd backend
   cp .env.example .env
   ```

3. **Update `.env` file**:
   ```env
   FIREBASE_PROJECT_ID=qualix-app-54546
   GOOGLE_APPLICATION_CREDENTIALS=firebase-service-account.json
   DEVELOPMENT_MODE=false
   ```

### Option 2: Development with Emulator

1. **Install Firebase CLI**:
   ```bash
   npm install -g firebase-tools
   ```

2. **Login to Firebase**:
   ```bash
   firebase login
   ```

3. **Initialize Firebase in project root**:
   ```bash
   firebase init
   ```
   - Select: Authentication, Firestore
   - Choose existing project: `qualix-app-54546`
   - Accept defaults for Firestore rules and indexes
   - Accept defaults for Authentication

4. **Set Environment Variables**:
   ```bash
   cd backend
   cp .env.example .env
   ```

5. **Update `.env` file**:
   ```env
   FIREBASE_PROJECT_ID=qualix-app-54546
   DEVELOPMENT_MODE=true
   FIREBASE_AUTH_EMULATOR_HOST=localhost:9099
   ```

6. **Start Firebase Emulators**:
   ```bash
   firebase emulators:start --only auth,firestore
   ```

## Firebase Console Setup

### 1. Enable Authentication

1. Go to Firebase Console → Authentication
2. Click "Get started"
3. Go to "Sign-in method" tab
4. Enable the following providers:
   - **Email/Password**: Enable
   - **Google**: Enable (optional)

### 2. Set up Firestore Database

1. Go to Firebase Console → Firestore Database
2. Click "Create database"
3. Choose "Start in test mode" (we'll add security rules later)
4. Select a location (choose closest to your users)

### 3. Configure Security Rules

**Firestore Rules** (`firestore.rules`):
```javascript
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    // Users can only access their own tenant's data
    match /projects/{projectId} {
      allow read, write: if request.auth != null 
        && request.auth.token.tenant_id == resource.data.tenant_id;
    }
    
    match /user-stories/{storyId} {
      allow read, write: if request.auth != null 
        && request.auth.token.tenant_id == resource.data.tenant_id;
    }
    
    match /test-cases/{caseId} {
      allow read, write: if request.auth != null 
        && request.auth.token.tenant_id == resource.data.tenant_id;
    }
    
    // Super admins can access all data
    match /{document=**} {
      allow read, write: if request.auth != null 
        && request.auth.token.role == 'super_admin';
    }
  }
}
```

**Authentication Rules** (set custom claims):
```javascript
// This would be set via Firebase Admin SDK or Cloud Functions
// Example custom claims for a user:
{
  "role": "project_manager",
  "tenant_id": "tenant-001"
}
```

## Testing the Setup

### 1. Test Frontend Connection

```bash
cd frontend
npm start
```

Visit `http://localhost:3000` and check the browser console for Firebase connection messages.

### 2. Test Backend Connection

```bash
cd backend
python3 -m uvicorn app.main:app --reload --port 8000
```

Visit `http://localhost:8000/docs` to see the API documentation.

### 3. Test Authentication Flow

1. Create a test user in Firebase Console → Authentication → Users
2. Set custom claims for the user:
   ```json
   {
     "role": "project_manager",
     "tenant_id": "tenant-001"
   }
   ```
3. Test login through the frontend application

## Troubleshooting

### Common Issues

1. **"Firebase app not initialized"**:
   - Check that environment variables are set correctly
   - Verify service account key path is correct

2. **"Permission denied" errors**:
   - Check Firestore security rules
   - Verify user has correct custom claims

3. **CORS errors**:
   - Add your domain to Firebase Console → Authentication → Settings → Authorized domains

4. **Emulator connection issues**:
   - Make sure emulators are running: `firebase emulators:start`
   - Check emulator ports in environment variables

### Environment Variables Summary

**Frontend (.env.local)**:
```env
REACT_APP_FIREBASE_API_KEY=AIzaSyAy0KFmHrnCxalyZOrp7TqfG23nsED6-rU
REACT_APP_FIREBASE_AUTH_DOMAIN=qualix-app-54546.firebaseapp.com
REACT_APP_FIREBASE_PROJECT_ID=qualix-app-54546
REACT_APP_FIREBASE_STORAGE_BUCKET=qualix-app-54546.firebasestorage.app
REACT_APP_FIREBASE_MESSAGING_SENDER_ID=1073250873270
REACT_APP_FIREBASE_APP_ID=1:1073250873270:web:a0edd7ce39e67124119b17
```

**Backend (.env)**:
```env
FIREBASE_PROJECT_ID=qualix-app-54546
GOOGLE_APPLICATION_CREDENTIALS=firebase-service-account.json
DEVELOPMENT_MODE=false
```

## Next Steps

1. Set up the environment files as described above
2. Generate and download the service account key
3. Enable Authentication and Firestore in Firebase Console
4. Configure security rules
5. Create test users with appropriate custom claims
6. Test the complete authentication flow

The application should now be able to connect to your Firebase project and handle authentication and data storage properly.