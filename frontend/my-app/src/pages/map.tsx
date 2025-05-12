import React, { useEffect } from "react";

declare global {
  interface Window {
    google: typeof google;
  }
}

export default function MapPage() {
  useEffect(() => {
    async function initMap(): Promise<void> {
      if (window.google && window.google.maps && window.google.maps.importLibrary) {
        const { Map } = await window.google.maps.importLibrary("maps") as google.maps.MapsLibrary;
        new Map(document.getElementById("map") as HTMLElement, {
          center: { lat: -34.397, lng: 150.644 },
          zoom: 8,
        });
      } else {
        console.error("Google Maps JS API is not loaded.");
      }
    }
    initMap();
  }, []);

  return <div id="map" style={{ width: "100%", height: "100vh" }} />;
}

