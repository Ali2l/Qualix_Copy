import { initializeApp } from 'firebase/app';
import { getAuth, Auth, connectAuthEmulator } from 'firebase/auth';
import { getFirestore, Firestore, connectFirestoreEmulator } from 'firebase/firestore';

// Firebase configuration interface
interface FirebaseConfig {
  apiKey: string;
  authDomain: string;
  projectId: string;
  storageBucket: string;
  messagingSenderId: string;
  appId: string;
}

// Firebase configuration from environment variables
const firebaseConfig: FirebaseConfig = {
  apiKey: process.env.REACT_APP_FIREBASE_API_KEY || 'AIzaSyAy0KFmHrnCxalyZOrp7TqfG23nsED6-rU',
  authDomain: process.env.REACT_APP_FIREBASE_AUTH_DOMAIN || 'qualix-app-54546.firebaseapp.com',
  projectId: process.env.REACT_APP_FIREBASE_PROJECT_ID || 'qualix-app-54546',
  storageBucket: process.env.REACT_APP_FIREBASE_STORAGE_BUCKET || 'qualix-app-54546.firebasestorage.app',
  messagingSenderId: process.env.REACT_APP_FIREBASE_MESSAGING_SENDER_ID || '1073250873270',
  appId: process.env.REACT_APP_FIREBASE_APP_ID || '1:1073250873270:web:a0edd7ce39e67124119b17',
};

// Initialize Firebase
const app = initializeApp(firebaseConfig);

// Initialize Firebase Authentication and get a reference to the service
export const auth: Auth = getAuth(app);

// Initialize Cloud Firestore and get a reference to the service
export const db: Firestore = getFirestore(app);

// Connect to Firebase emulators in development
if (process.env.REACT_APP_USE_FIREBASE_EMULATOR === 'true' && process.env.NODE_ENV === 'development') {
  const authEmulatorHost = process.env.REACT_APP_FIREBASE_EMULATOR_HOST || 'localhost';
  const authEmulatorPort = process.env.REACT_APP_FIREBASE_AUTH_EMULATOR_PORT || '9099';
  const firestoreEmulatorPort = process.env.REACT_APP_FIREBASE_FIRESTORE_EMULATOR_PORT || '8080';

  try {
    // Connect to Auth emulator
    connectAuthEmulator(auth, `http://${authEmulatorHost}:${authEmulatorPort}`, {
      disableWarnings: true
    });

    // Connect to Firestore emulator
    connectFirestoreEmulator(db, authEmulatorHost, parseInt(firestoreEmulatorPort));

    console.log('Connected to Firebase emulators');
  } catch (error) {
    console.warn('Firebase emulator connection failed:', error);
  }
}

// Export the Firebase app instance
export default app;