# Firebase Authentication Components

This directory contains all authentication-related components for the Qualix frontend application.

## Components

### AuthProvider (`contexts/AuthContext.tsx`)
The main authentication context that wraps the entire application and provides:
- `currentUser`: Current authenticated user with custom claims (role, tenantId)
- `loading`: Authentication state loading indicator
- `login(email, password)`: Login with email and password
- `register(email, password)`: Register new user with email and password
- `logout()`: Sign out current user
- `hasRole(role)`: Check if user has specific role
- `hasAnyRole(roles[])`: Check if user has any of the specified roles

### LoginForm
Ant Design-based login form component with:
- Email and password validation
- Error handling and display
- Automatic redirect to `/projects` after successful login
- Link to registration form

### RegisterForm
Ant Design-based registration form component with:
- Email and password validation
- Password confirmation
- Error handling and display
- Automatic redirect to `/projects` after successful registration
- Link to login form

### RequireAuth
Wrapper component that protects routes requiring authentication:
- Redirects unauthenticated users to `/login`
- Shows loading spinner while authentication state is being determined
- Preserves intended destination for post-login redirect

### RequireRole
Wrapper component that protects routes requiring specific roles:
- Can require a specific role or allow multiple roles
- Shows 403 error page or redirects to fallback path
- Automatically redirects unauthenticated users to login

## Usage Examples

### Basic Route Protection
```tsx
import { RequireAuth } from './components/auth';

<Route path="/dashboard" element={
  <RequireAuth>
    <DashboardPage />
  </RequireAuth>
} />
```

### Role-Based Route Protection
```tsx
import { RequireRole } from './components/auth';

<Route path="/admin" element={
  <RequireRole allowedRoles={['tenant_admin', 'super_admin']}>
    <AdminPage />
  </RequireRole>
} />
```

### Using Auth Context
```tsx
import { useAuth } from './contexts/AuthContext';

const MyComponent = () => {
  const { currentUser, logout, hasRole } = useAuth();
  
  return (
    <div>
      <p>Welcome, {currentUser?.email}</p>
      {hasRole('admin') && <AdminButton />}
      <button onClick={logout}>Logout</button>
    </div>
  );
};
```

## Environment Variables

Required environment variables in `.env`:

```env
# Firebase Configuration
REACT_APP_FIREBASE_API_KEY=your_api_key_here
REACT_APP_FIREBASE_AUTH_DOMAIN=your_project.firebaseapp.com
REACT_APP_FIREBASE_PROJECT_ID=your_project_id
REACT_APP_FIREBASE_STORAGE_BUCKET=your_project.appspot.com
REACT_APP_FIREBASE_MESSAGING_SENDER_ID=your_sender_id
REACT_APP_FIREBASE_APP_ID=your_app_id

# Firebase Emulator (for development)
REACT_APP_USE_FIREBASE_EMULATOR=true
REACT_APP_FIREBASE_EMULATOR_HOST=localhost
REACT_APP_FIREBASE_AUTH_EMULATOR_PORT=9099
REACT_APP_FIREBASE_FIRESTORE_EMULATOR_PORT=8080
```

## Features

- ✅ Email/password authentication
- ✅ User registration
- ✅ Custom claims support (roles, tenant isolation)
- ✅ Automatic token refresh
- ✅ Token storage in localStorage for API calls
- ✅ Protected routing with role-based access control
- ✅ Firebase emulator support for development
- ✅ Ant Design UI components
- ✅ TypeScript support
- ✅ Error handling and user feedback

## User Roles

The system supports the following roles:
- `super_admin`: Platform-wide access
- `tenant_admin`: Organization-level management
- `project_manager`: Project oversight and approval
- `qa_engineer`: Test case creation and validation
- `viewer`: Read-only access