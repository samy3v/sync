import React, { useState, useRef } from "react";
import { useNavigate } from "react-router-dom";
import "./UploadTakeout.css";

const API_URL = process.env.REACT_APP_API_URL;

const UploadTakeout: React.FC = () => {
  const navigate = useNavigate();
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [result, setResult] = useState<Record<string, unknown> | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [locationResult, setLocationResult] = useState<Record<string, unknown> | null>(null);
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
    formData.append("uid", "test_user");

    try {
      const res = await fetch(`${API_URL}/upload_takeout`, {
        method: "POST",
        body: formData,
      });
      if (!res.ok) {
        const errorData = await res.json();
        throw new Error(errorData.error || "Upload failed");
      }
      const data = await res.json();
      setResult(data);

      setTimeout(() => {
        navigate("/recommendations", {
          state: { message: "Upload successful! Enter a city to get personalized recommendations." }
        });
      }, 2000);
    } catch (err) {
      const message = err instanceof Error ? err.message : "Unknown error";
      setError(message);
    } finally {
      setUploading(false);
    }
  };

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
          const res = await fetch(`${API_URL}/api/location/share`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ latitude, longitude }),
          });
          if (!res.ok) throw new Error("Failed to share location");
          const data = await res.json();
          setLocationResult(data);
        } catch (err) {
          const message = err instanceof Error ? err.message : "Unknown error";
          setLocationError(message);
        }
      },
      (err) => {
        setLocationError(`Unable to retrieve your location: ${err.message} (code ${err.code})`);
      }
    );
  };

  return (
    <div className="upload-page">
      <h1>Upload Google Takeout</h1>
      <p className="subtitle">
        Upload your Google Takeout <b>.zip</b> file to generate your personalized profile. <br />
        We never store your data.
      </p>
      <form onSubmit={handleSubmit} className="upload-form">
        <div
          className={`drop-zone ${dragActive ? "active" : ""}`}
          onDragEnter={handleDrag}
          onDragLeave={handleDrag}
          onDragOver={handleDrag}
          onDrop={handleDrop}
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
          <div className="icon">
            <span role="img" aria-label="Upload">📁</span>
          </div>
          {file ? (
            <span className="file-name">{file.name}</span>
          ) : (
            <span className="placeholder">Drag & drop your .zip file here, or click to select</span>
          )}
        </div>
        <button type="submit" disabled={!file || uploading} className="upload-btn">
          {uploading ? "Uploading..." : "Upload"}
        </button>
      </form>

      {error && <div className="upload-error">{error}</div>}

      {result && (
        <div className="upload-result">
          <h3>User Profile (parsed)</h3>
          <pre>{JSON.stringify(result, null, 2)}</pre>
        </div>
      )}

      <hr className="section-divider" />

      <h2>Share Your Current Location</h2>
      <p className="subtitle">
        Share your location to help us personalize your recommendations.
      </p>
      <button onClick={handleShareLocation} className="location-btn">
        <span role="img" aria-label="Map Pin">📍</span> Share My Location
      </button>

      {locationError && <div className="upload-error">{locationError}</div>}

      {locationResult && (
        <div className="location-result">
          <h3>Location Shared</h3>
          <pre>{JSON.stringify(locationResult, null, 2)}</pre>
        </div>
      )}
    </div>
  );
};

export default UploadTakeout;
