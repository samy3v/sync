import "./SignUp.css"
import { useState } from "react"
import { signInWithPopup } from "firebase/auth";
import { useNavigate } from "react-router-dom";
import { setDoc, doc } from "firebase/firestore";
import { db, auth, googleProvider } from "../firebase";

export default function SignUp() {

    const [authError, setAuthError] = useState("");
    const navigate = useNavigate();
  
    const handleGoogleSignUp = async () => {
      try {
        const result = await signInWithPopup(auth, googleProvider);
        const user = result.user;
        // Save user info to Firestore
        await setDoc(doc(db, "users", user.uid), {
          uid: user.uid,
          displayName: user.displayName,
          email: user.email,
          photoURL: user.photoURL,
          createdAt: new Date()
        }, { merge: true });
        navigate("/recommendations");
      } catch (error: any) {
        setAuthError(error.message || "Google sign-in failed");
      }
    };

    return(  
        <div className="login">
        <h4>Sign Up</h4>

        <button className="btn" style={{marginTop: '20px', background: '#4285F4'}} onClick={handleGoogleSignUp}>
            Sign up with Google
        </button>
        {authError && <p style={{color: 'red'}}>{authError}</p>}
        <a className="link" href="/login">Use Existing Login</a>
        <br />
        <a className="link" href="/">Back to Home</a>
        </div>
    );
}

