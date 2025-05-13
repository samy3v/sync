import React from "react";
import { Link } from "react-router-dom";
import "./Home.css";

import { useNavigate } from "react-router-dom";

export default function HomePage() {
  const navigate = useNavigate();
  return (
    <div className="homepage">
      {/* Navigation bar with Login and Sign Up buttons */}
      <div className="navbar">
        <Link to="/upload-takeout">
          <button className="nav-btn">Upload Takeout</button>
        </Link>
        <Link to="/Login">
          <button className="nav-btn">Login</button>
        </Link>
        <Link to="/SignUp">
          <button className="nav-btn">Sign Up</button>
        </Link>
      </div>

      {/* Hero Section */}
      <header className="hero">
        <div className="hero-overlay">
          <h1 className="hero-title">Sync</h1>
          <p className="hero-subtitle">Customize your living experiences</p>
          <button className="cta-button" onClick={() => navigate("/recommendations")}>Get Started</button>
        </div>
      </header>

      {/* About Section */}
      <section className="about">
        <h2>About Us</h2>
        <p>
          Sync revolutionizes the college moving experience by analyzing your Google Maps search history to understand your lifestyle preferences and provide tailored suggestions for ideal locations in your new hometown.
        </p>
      </section>

      {/* Footer */}
      <footer className="footer">
        <p>&copy; All rights reserved.</p>
      </footer>
    </div>
  );
}
