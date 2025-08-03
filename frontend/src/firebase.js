import { initializeApp } from 'firebase/app';
import { getAuth } from 'firebase/auth';
import { getFirestore } from 'firebase/firestore';

// Firebase configuration
// Note: These are public configuration values and are safe to expose
const firebaseConfig = {
  apiKey: "AIzaSyAmedBniTWaAGcCJO6gbrzVEarcUQzZ5hs",
  authDomain: "hostelease-bb467.firebaseapp.com",
  databaseURL: "https://hostelease-bb467-default-rtdb.firebaseio.com",
  projectId: "hostelease-bb467",
  storageBucket: "hostelease-bb467.firebasestorage.app",
  messagingSenderId: "196469318531",
  appId: "1:196469318531:web:03322f6bf633481632ccb6"
};

// Initialize Firebase
const app = initializeApp(firebaseConfig);

// Initialize Firebase Authentication and get a reference to the service
export const auth = getAuth(app);

// Initialize Cloud Firestore and get a reference to the service
export const db = getFirestore(app);

export default app;