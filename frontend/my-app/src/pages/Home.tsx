import React from "react";
import "./Home.css";

export default function HomePage() {
  return (
    <div className="homepage">
      {/* Hero Section */}
      <header className="hero">
        <div className="hero-overlay">
          <h1 className="hero-title">Sync</h1>
          <p className="hero-subtitle">
            Customize your living experiences
          </p>
          <button className="cta-button">Get Started</button>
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
        <p>&copy;  All rights reserved.</p>
      </footer>
    </div>
  );
}
