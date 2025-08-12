# Firebase Setup Guide

This guide will help you set up Firebase as the authentication provider for the Qualix multi-tenant application. In Qualix's hybrid architecture, **Firebase is used exclusively for authentication**, while MongoDB handles all data storage.

## Firebase Project Configuration

Your Firebase project details:
- **Project ID**: `qualix-app-54546`
- **Auth Domain**: `qualix-app-54546.firebaseapp.com`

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
   REACT_APP_FIREBASE_MESSAGING_SENDER_ID=1073250873270
   REACT_APP_FIREBASE_APP_ID=1:1073250873270:web:a0edd7ce39e67124119b17
   REACT_APP_API_BASE_URL=http://localhost:8000
   REACT_APP_TENANT_SUBDOMAIN_ENABLED=true
   REACT_APP_DEFAULT_TENANT=default
   REACT_APP_CENTRAL_AUTH_DOMAIN=login.qualix.com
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
   MONGODB_MASTER_URI=mongodb://localhost:27017
   TENANT_SUBDOMAIN_ENABLED=true
   CENTRAL_AUTH_DOMAIN=login.qualix.com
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
   - Select: Authentication only
   - Choose existing project: `qualix-app-54546`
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
   MONGODB_MASTER_URI=mongodb://localhost:27017
   TENANT_SUBDOMAIN_ENABLED=true
   ```

6. **Start Firebase Emulators**:
   ```bash
   firebase emulators:start --only auth
   ```

## Firebase Console Setup

### 1. Enable Authentication

1. Go to Firebase Console → Authentication
2. Click "Get started"
3. Go to "Sign-in method" tab
4. Enable the following providers:
   - **Email/Password**: Enable
   - **Google**: Enable (optional)

### 2. Configure Custom Claims

In Qualix's multi-tenant architecture, Firebase custom claims are essential for role-based access control and tenant identification. These custom claims are attached to user tokens and accessed by both frontend and backend services.

#### Required Custom Claims

1. **Role-based access control**:
   ```json
   {
     "role": "project_manager"
   }
   ```
   Valid roles (in ascending order of permissions):
   - `viewer` - Read-only access
   - `qa_engineer` - Can create/edit test cases
   - `project_manager` - Can manage projects and approve test cases
   - `tenant_admin` - Full admin access to their tenant
   - `super_admin` - Full system access across all tenants

2. **Tenant identification**:
   ```json
   {
     "tenant_id": "tenant1"
   }
   ```
   - Links users to their specific tenant
   - Used by middleware for database routing
   - Controls subdomain access permissions

#### Setting Custom Claims

Custom claims are set through the Backend API or directly via Firebase Admin SDK. Here's an example using the Firebase Admin SDK:

```python
# Using Firebase Admin SDK to set custom claims
from firebase_admin import auth

uid = "firebase-user-id"
auth.set_custom_user_claims(uid, {
    "role": "project_manager",
    "tenant_id": "tenant1"
})
```

Through the Qualix API (requires super_admin or tenant_admin role):
```http
POST /api/v1/auth/users/{uid}/claims
Content-Type: application/json

{
  "role": "project_manager",
  "tenant_id": "tenant1"
}
```

## Testing the Multi-Tenant Authentication Setup

### 1. Configure Local Development for Multi-Tenancy

Update your hosts file (`/etc/hosts`) to support local subdomain testing:
```
127.0.0.1  login.qualix.local
127.0.0.1  tenant1.qualix.local
127.0.0.1  tenant2.qualix.local
127.0.0.1  default.qualix.local
```

### 2. Start Frontend and Backend Services

```bash
# Start backend
cd backend
python3 -m uvicorn app.main:app --reload --port 8000 --host 0.0.0.0

# Start frontend
cd frontend
npm start
```

### 3. Test Multi-Tenant Authentication Flow

1. Create test users in Firebase Console → Authentication → Users
2. Set custom claims for each user through the API:
   ```http
   POST /api/v1/auth/users/{uid}/claims
   Content-Type: application/json
   
   {
     "role": "project_manager",
     "tenant_id": "tenant1"
   }
   ```
3. Access the central login portal: `http://login.qualix.local:3000`
4. After authentication, you should be redirected to: `http://tenant1.qualix.local:3000`
5. Test authorization by verifying role-based menu visibility

## Troubleshooting

### Common Issues

1. **"Firebase app not initialized"**:
   - Check that environment variables are set correctly
   - Verify service account key path is correct
   - Confirm Firebase configuration in frontend

2. **Custom claims not working**:
   - Remember that custom claims may take up to an hour to propagate
   - Force token refresh: `await firebase.auth().currentUser.getIdToken(true)`
   - Check backend logs for token validation issues

3. **Subdomain routing issues**:
   - Verify hosts file configuration
   - Check TENANT_SUBDOMAIN_ENABLED is set to true
   - Ensure tenant_id in claims matches subdomain

4. **CORS errors**:
   - Add all tenant subdomains to Firebase Console → Authentication → Settings → Authorized domains

5. **Tenant not found errors**:
   - Verify tenant exists in master database
   - Check subdomain matches tenant_id in database
   - Ensure tenant database exists and is accessible

### Environment Variables Summary

**Frontend (.env.local)**:
```env
# Firebase Authentication Configuration
REACT_APP_FIREBASE_API_KEY=AIzaSyAy0KFmHrnCxalyZOrp7TqfG23nsED6-rU
REACT_APP_FIREBASE_AUTH_DOMAIN=qualix-app-54546.firebaseapp.com
REACT_APP_FIREBASE_PROJECT_ID=qualix-app-54546
REACT_APP_FIREBASE_MESSAGING_SENDER_ID=1073250873270
REACT_APP_FIREBASE_APP_ID=1:1073250873270:web:a0edd7ce39e67124119b17

# API and Multi-Tenant Configuration
REACT_APP_API_BASE_URL=http://localhost:8000
REACT_APP_TENANT_SUBDOMAIN_ENABLED=true
REACT_APP_DEFAULT_TENANT=default
REACT_APP_CENTRAL_AUTH_DOMAIN=login.qualix.com
```

**Backend (.env)**:
```env
# Firebase Authentication Configuration
FIREBASE_PROJECT_ID=qualix-app-54546
GOOGLE_APPLICATION_CREDENTIALS=firebase-service-account.json
DEVELOPMENT_MODE=false

# MongoDB and Multi-Tenant Configuration
MONGODB_MASTER_URI=mongodb+srv://username:password@cluster.mongodb.net
TENANT_SUBDOMAIN_ENABLED=true
CENTRAL_AUTH_DOMAIN=login.qualix.com
MONGODB_USERNAME=qualix_admin
MONGODB_PASSWORD=secure_password

# LLM Service Configuration (Optional)
LLM_PROVIDER=ollama
LLM_MODEL=llama2
LLM_ENDPOINT=http://localhost:11434/api/generate
```

## Next Steps

1. Set up environment files with Firebase authentication and multi-tenant configuration
2. Generate and download the Firebase service account key for backend authentication
3. Enable Authentication in Firebase Console and add all tenant subdomains to Authorized Domains
4. Create test users and assign appropriate roles and tenant_id via custom claims
5. Configure MongoDB databases for each tenant
6. Test the complete multi-tenant authentication flow using subdomains

The application should now properly use Firebase for authentication while storing all data in MongoDB tenant databases, implementing proper security isolation between tenants.

## Important Notes

- **Firestore Is Not Used**: The Qualix application has migrated all data storage to MongoDB. Firebase is used exclusively for authentication.
- **Custom Claims Are Critical**: Both `role` and `tenant_id` custom claims are essential for the proper functioning of the multi-tenant system.
- **Token Refresh**: After changing custom claims, users need to get a new token to access the updated claims.
- **Database-Per-Tenant**: Each tenant has a separate MongoDB database for complete data isolation.