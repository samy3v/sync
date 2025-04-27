import React, { useEffect } from "react";

export default function MapPage() {
  useEffect(() => {
    async function initMap(): Promise<void> {
      const { Map } = await google.maps.importLibrary("maps") as google.maps.MapsLibrary;
      new Map(document.getElementById("map") as HTMLElement, {
        center: { lat: -34.397, lng: 150.644 },
        zoom: 8,
      });
    }
    initMap();
  }, []);

  return <div id="map" style={{ width: "100%", height: "100vh" }} />;
}
