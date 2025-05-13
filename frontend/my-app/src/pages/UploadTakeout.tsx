import React, { useState, useRef } from "react";
import { useNavigate } from "react-router-dom";

const cardStyle: React.CSSProperties = {
  width: '100vw',
  minHeight: '100vh',
  margin: 0,
  padding: 0,
  background: "#f9f9fb",
  borderRadius: 0,
  boxShadow: "none",
  display: "flex",
  flexDirection: "column",
  alignItems: "center",
  justifyContent: "flex-start",
};

const innerStyle: React.CSSProperties = {
  width: '70%',
  maxWidth: 900,
  margin: '32px auto',
  display: 'flex',
  flexDirection: 'column',
  alignItems: 'center',
};

const buttonStyle: React.CSSProperties = {
  padding: "10px 16px",
  borderRadius: 8,
  border: "none",
  background: "#2b6cb0",
  color: "#fff",
  fontWeight: 600,
  fontSize: 16,
  cursor: "pointer",
  marginTop: 12,
  marginBottom: 8,
  transition: "background 0.2s",
};

const errorStyle: React.CSSProperties = {
  color: "#e53e3e",
  background: "#fff5f5",
  padding: 12,
  borderRadius: 8,
  marginTop: 12,
  width: "100%",
  textAlign: "center",
};

const UploadTakeout: React.FC = () => {
  const navigate = useNavigate();
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);
  const [locationResult, setLocationResult] = useState<any>(null);
  const [locationError, setLocationError] = useState<string | null>(null);
  const [dragActive, setDragActive] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files.length > 0) {
      setFile(e.target.files[0]);
    }
  };

  const handleDrop = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      setFile(e.dataTransfer.files[0]);
    }
  };

  const handleDrag = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) return;
    setUploading(true);
    setError(null);
    setResult(null);
    const formData = new FormData();
    formData.append("file", file);
    formData.append("uid", "test_user"); // TODO: Replace with actual user ID from auth

    try {
      const res = await fetch("http://localhost:5000/upload_takeout", {
        method: "POST",
        body: formData,
      });
      if (!res.ok) {
        const errorData = await res.json();
        throw new Error(errorData.error || "Upload failed");
      }
      const data = await res.json();
      setResult(data);
      
      // Show success message and redirect after 2 seconds
      setTimeout(() => {
        navigate("/recommendations", { 
          state: { 
            message: "Upload successful! Enter a city to get personalized recommendations." 
          }
        });
      }, 2000);
    } catch (err: any) {
      setError(err.message || "Unknown error");
    } finally {
      setUploading(false);
    }
  };

  // Handle geolocation sharing
  const handleShareLocation = async () => {
    setLocationError(null);
    setLocationResult(null);
    if (!navigator.geolocation) {
      setLocationError("Geolocation is not supported by your browser.");
      return;
    }
    navigator.geolocation.getCurrentPosition(
      async (position) => {
        const { latitude, longitude } = position.coords;
        try {
          const res = await fetch("http://localhost:5000/api/location/share", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ latitude, longitude }),
          });
          if (!res.ok) throw new Error("Failed to share location");
          const data = await res.json();
          setLocationResult(data);
        } catch (err: any) {
          setLocationError(err.message || "Unknown error");
        }
      },
      (err) => {
        setLocationError(`Unable to retrieve your location: ${err.message} (code ${err.code})`);
      }
    );
  };

  return (
    <div style={cardStyle}>
      <h1 style={{ fontWeight: 700, fontSize: 28, marginBottom: 8 }}>Upload Google Takeout</h1>
      <p style={{ color: "#4a5568", marginBottom: 24, textAlign: "center" }}>
        Upload your Google Takeout <b>.zip</b> file to generate your personalized profile. <br />
        We never store your data.
      </p>
      <form onSubmit={handleSubmit} style={{ width: "100%" }}>
        <div
          onDragEnter={handleDrag}
          onDragLeave={handleDrag}
          onDragOver={handleDrag}
          onDrop={handleDrop}
          style={{
            border: dragActive ? "2px solid #3182ce" : "2px dashed #cbd5e1",
            background: dragActive ? "#ebf8ff" : "#f1f5f9",
            borderRadius: 12,
            padding: 32,
            textAlign: "center",
            cursor: "pointer",
            marginBottom: 18,
            transition: "border 0.2s, background 0.2s",
            maxWidth: 340,
            marginLeft: 'auto',
            marginRight: 'auto',
          }}
          onClick={() => inputRef.current?.click()}
        >
          <input
            ref={inputRef}
            type="file"
            accept=".zip"
            onChange={handleFileChange}
            disabled={uploading}
            style={{ display: "none" }}
          />
          <div style={{ fontSize: 40, color: "#3182ce", marginBottom: 8 }}>
            <span role="img" aria-label="Upload">📁</span>
          </div>
          {file ? (
            <span style={{ color: "#2b6cb0", fontWeight: 600 }}>{file.name}</span>
          ) : (
            <span style={{ color: "#4a5568" }}>Drag & drop your .zip file here, or click to select</span>
          )}
        </div>
        <button
          type="submit"
          disabled={!file || uploading}
          style={{ ...buttonStyle, opacity: !file || uploading ? 0.6 : 1 }}
        >
          {uploading ? "Uploading..." : "Upload"}
        </button>
      </form>
      {error && <div style={{ ...errorStyle, marginTop: 10, marginBottom: 0 }}>{error}</div>}
      {result && (
        <div style={{ marginTop: 10, width: "100%" }}>
          <h3 style={{ fontWeight: 600, fontSize: 20, marginBottom: 8 }}>User Profile (parsed)</h3>
          <pre style={{ background: "#f6f8fa", padding: 14, borderRadius: 8, maxHeight: 320, overflow: "auto" }}>
            {JSON.stringify(result, null, 2)}
          </pre>
        </div>
      )}
      {/* Limit whitespace below upload to max 100px */}
      <div style={{ minHeight: 0, height: (!error && !result) ? '32px' : '0', maxHeight: '2px' }} />
      <hr style={{ margin: '0 0 10px 0', width: "100%" }} />
      <h2 style={{ fontWeight: 700, fontSize: 22, marginBottom: 10 }}>Share Your Current Location</h2>
      <p style={{ color: "#4a5568", marginBottom: 16, textAlign: "center" }}>
        Share your location to help us personalize your recommendations.
      </p>
      <button
        onClick={handleShareLocation}
        style={{ ...buttonStyle, background: "#319795" }}
      >
        <span role="img" aria-label="Map Pin">📍</span> Share My Location
      </button>
      {locationError && <div style={errorStyle}>{locationError}</div>}
      {locationResult && (
        <div style={{ marginTop: 18, width: "100%" }}>
          <h3 style={{ fontWeight: 600, fontSize: 18, marginBottom: 6 }}>Location Shared</h3>
          <pre style={{ background: "#f6f8fa", padding: 12, borderRadius: 8, maxHeight: 180, overflow: "auto" }}>
            {JSON.stringify(locationResult, null, 2)}
          </pre>
        </div>
      )}
    </div>
  );
};

export default UploadTakeout;
