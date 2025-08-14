import { initializeApp } from 'firebase/app';
import { getAuth, Auth } from 'firebase/auth';
import { getFirestore, Firestore } from 'firebase/firestore';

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

// Emulator connections removed: app always targets real Firebase

// Export the Firebase app instance
export default app;