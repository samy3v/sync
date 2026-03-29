import "./Login.css"
import { useState } from "react"
import { signInWithEmailAndPassword, signInWithPopup } from "firebase/auth"
import { useNavigate } from "react-router-dom"
import { auth, googleProvider } from "../firebase"

export default function LoginPage() {
  const [emailError, setEmailError] = useState("");
  const [passwordError, setPasswordError] = useState("");
  const [authError, setAuthError] = useState("");
  const navigate = useNavigate();

  const handleSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setAuthError("");
    const form = event.target as HTMLFormElement;
    const email = form.email.value;
    const password = form.password.value;

    let hasError = false;
    if (email === "") {
      setEmailError("This field cannot be empty.");
      hasError = true;
    } else {
      setEmailError("");
    }

    if (password === "") {
      setPasswordError("This field cannot be empty.");
      hasError = true;
    } else {
      setPasswordError("");
    }

    if (hasError) return;

    try {
      await signInWithEmailAndPassword(auth, email, password);
      navigate("/recommendations");
    } catch (error) {
      const message = error instanceof Error ? error.message : "Login failed";
      setAuthError(message);
    }
  }

  const handleGoogleLogin = async () => {
    try {
      await signInWithPopup(auth, googleProvider);
      navigate("/recommendations");
    } catch (error) {
      const message = error instanceof Error ? error.message : "Google sign-in failed";
      setAuthError(message);
    }
  }

  return (
    <div className="login">
      <h4>Login</h4>
      <form onSubmit={handleSubmit}>
        <div className="text-area">
          <input
            type="email"
            id="email"
            className="text-input"
            name="email"
            defaultValue=""
            placeholder="email@email.com"
          />
          {emailError !== "" && <p>{emailError}</p>}
        </div>

        <div className="text-area">
          <input
            type="password"
            id="password"
            className="text-input"
            name="password"
            defaultValue=""
            placeholder="password"
          />
          {passwordError !== "" && <p>{passwordError}</p>}
        </div>

        <input
          type="submit"
          value="LOGIN"
          className="btn"
        />
      </form>

      <button
        className="btn"
        style={{ marginTop: '12px', background: '#4285F4' }}
        onClick={handleGoogleLogin}
      >
        Sign in with Google
      </button>

      {authError && <p style={{ color: 'red', marginTop: '10px' }}>{authError}</p>}

      <a className="link" href="/signup">Sign Up</a>
      <br />
      <a className="link" href="/">Back to Home</a>
    </div>
  );
}
