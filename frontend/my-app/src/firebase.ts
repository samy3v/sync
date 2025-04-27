import { initializeApp } from "firebase/app";
import { getAuth, GoogleAuthProvider } from "firebase/auth";
import { getFirestore } from "firebase/firestore";
import { getStorage } from "firebase/storage";

const firebaseConfig = {
  apiKey: "AIzaSyAK-XYtMrVjIgsmexbmgCThc86_69FrX9Y",
  authDomain: "sync-45fcf.firebaseapp.com",
  projectId: "sync-45fcf",
  storageBucket: "sync-45fcf.appspot.com",
  messagingSenderId: "871420197517",
  appId: "1:871420197517:web:4d89077b23eda20eebc0c4",
  measurementId: "G-N73VZ7HT86"
};

const app = initializeApp(firebaseConfig);
const auth = getAuth(app);
const db = getFirestore(app);
const storage = getStorage(app);
const googleProvider = new GoogleAuthProvider();

export { app, auth, db, storage, googleProvider };