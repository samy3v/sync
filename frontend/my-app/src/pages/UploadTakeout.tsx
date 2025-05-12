import React, { useState } from "react";

const UploadTakeout: React.FC = () => {
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);
  const [locationResult, setLocationResult] = useState<any>(null);
  const [locationError, setLocationError] = useState<string | null>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files.length > 0) {
      setFile(e.target.files[0]);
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
    try {
      const res = await fetch("http://localhost:5000/api/takeout/upload", {
        method: "POST",
        body: formData,
      });
      if (!res.ok) throw new Error("Upload failed");
      const data = await res.json();
      setResult(data.user_profile);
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
    console.debug('[Geolocation] Starting location share');
    if (!navigator.geolocation) {
      setLocationError("Geolocation is not supported by your browser.");
      console.debug('[Geolocation] Geolocation not supported');
      return;
    }
    navigator.geolocation.getCurrentPosition(
      async (position) => {
        const { latitude, longitude } = position.coords;
        console.debug(`[Geolocation] Got position: lat=${latitude}, lng=${longitude}`);
        try {
          const res = await fetch("http://localhost:5000/api/location/share", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ latitude, longitude }),
          });
          if (!res.ok) {
            console.debug('[Geolocation] Backend responded with error', res.status);
            throw new Error("Failed to share location");
          }
          const data = await res.json();
          setLocationResult(data);
          console.debug('[Geolocation] Location shared successfully', data);
        } catch (err: any) {
          setLocationError(err.message || "Unknown error");
          console.debug('[Geolocation] Fetch error', err);
        }
      },
      (err) => {
        setLocationError(`Unable to retrieve your location: ${err.message} (code ${err.code})`);
        console.debug('[Geolocation] Error retrieving location', err);
      }
    );
  };

  return (
    <div style={{ maxWidth: 600, margin: "2rem auto", padding: 24, background: "#fff", borderRadius: 12, boxShadow: "0 2px 8px rgba(0,0,0,0.1)" }}>
      <h2>Upload Google Takeout Data</h2>
      <form onSubmit={handleSubmit}>
        <input
          type="file"
          accept=".zip"
          onChange={handleFileChange}
          disabled={uploading}
          style={{ marginBottom: 16 }}
        />
        <br />
        <button type="submit" disabled={!file || uploading} style={{ padding: "8px 24px" }}>
          {uploading ? "Uploading..." : "Upload"}
        </button>
      </form>
      <hr style={{ margin: '32px 0' }} />
      <h2>Share Current Location</h2>
      <button onClick={handleShareLocation} style={{ padding: "8px 24px", marginBottom: 8 }}>Share My Location</button>
      {locationError && <div style={{ color: "red", marginTop: 8 }}>{locationError}</div>}
      {locationResult && (
        <div style={{ marginTop: 16 }}>
          <h3>Location Shared</h3>
          <pre style={{ background: "#f6f8fa", padding: 12, borderRadius: 6, maxHeight: 200, overflow: "auto" }}>
            {JSON.stringify(locationResult, null, 2)}
          </pre>
        </div>
      )}
      {error && <div style={{ color: "red", marginTop: 16 }}>{error}</div>}
      {result && (
        <div style={{ marginTop: 24 }}>
          <h3>User Profile (parsed)</h3>
          <pre style={{ background: "#f6f8fa", padding: 12, borderRadius: 6, maxHeight: 400, overflow: "auto" }}>
            {JSON.stringify(result, null, 2)}
          </pre>
        </div>
      )}
    </div>
  );
};

export default UploadTakeout;
