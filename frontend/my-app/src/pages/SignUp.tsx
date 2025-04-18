import "./SignUp.css"
import { useState } from "react"
import { signInWithPopup } from "firebase/auth";
import { useNavigate } from "react-router-dom";
import { setDoc, doc } from "firebase/firestore";
import { db, auth, googleProvider } from "../firebase";

export default function SignUp() {
    const [userNameError, setUserNameError] = useState("");
    const [emailError, setEmailError] = useState("");
    const [passwordError, setPasswordError] = useState("");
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
        navigate("/");
      } catch (error: any) {
        setAuthError(error.message || "Google sign-in failed");
      }
    };
    const handleSubmitErrors = (event:any) => {
        event.preventDefault();
        const username = event.target[0].value;
        const email = event.target[1].value;
        const password = event.target[2].value;

        if (username === "") {
            setUserNameError("This field cannot be empty.");
        } else {
            setUserNameError("");
        }
        
        if (email === "") {
            setEmailError("This field cannot be empty.");
        } else {
            setEmailError("");
        }

        if (password === "") {
            setPasswordError("This field cannot be empty.");
        } else {
            setPasswordError("");
        }
        
    }
    return(  
        <div className="login">
        <h4>Sign Up</h4>
        <form onSubmit={handleSubmitErrors}>
            <div className="text_area">
            <input
                type="text"
                id="username"
                className="text_input"
                name="username"
                defaultValue=""
                placeholder="username"
            />
            {userNameError !== "" && <p>{userNameError}</p>}
            </div>

            <div className="text_area">
            <input
                type="text"
                id="email"
                className="text_input"
                name="email"
                defaultValue=""
                placeholder="email@email.com"
            />
            {emailError !== "" && <p>{emailError}</p>}
            </div>

            <div className="text_area">
            <input
                type="password"
                id="password"
                className="text_input"
                name="password"
                defaultValue=""
                placeholder="password"
            />
            {passwordError !== "" && <p>{passwordError}</p>}
            </div>

            <input
            type="submit"
            value="SIGN UP"
            className="btn"
            />
        </form>
        <button className="btn" style={{marginTop: '20px', background: '#4285F4'}} onClick={handleGoogleSignUp}>
            Sign up with Google
        </button>
        {authError && <p style={{color: 'red'}}>{authError}</p>}
        <a className="link" href="/login">Back To Login</a>
        </div>
    );
}

