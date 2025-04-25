import "./Login.css"
import { useState } from "react"

export default function LoginPage() {
  const [emailError, setEmailError] = useState("");
  const [passwordError, setPasswordError] = useState("");
  const handleSubmitErrors = (event:any) => {
    event.preventDefault();
    // console.log(event.target[0].value);
    // console.log(event.target[1].value);
    const email = event.target[0].value;
    const password = event.target[1].value;
    if (email === "") {
      setEmailError("This field cannot be empty.");
    } else {
      setEmailError("");
    }

    if (password === "") {
      setPasswordError("This field cannot be empty.");
    }else {
      setPasswordError("");
    }
  }
  return(  
    <div className="login">
      <h4>Login</h4>
      <form onSubmit={handleSubmitErrors}>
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
          value="LOGIN"
          className="btn"
        />
      </form>
      <a className="link" href="/signup">Sign Up</a>
      <br />
      <a className="link" href="/">Back to Home</a>
    </div>
  );
}