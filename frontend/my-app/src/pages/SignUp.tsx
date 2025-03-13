import "./SignUp.css"
import { useState } from "react"

export default function SignUp() {
    const [userNameError, setUserNameError] = useState("");
    const [emailError, setEmailError] = useState("");
    const [passwordError, setPasswordError] = useState("");
    const handleSubmitErrors = (event:any) => {
        event.preventDefault();
        // console.log(event.target[0].value);
        // console.log(event.target[1].value);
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
        <a className="link" href="/login">Back To Login</a>
        </div>
    );
}

