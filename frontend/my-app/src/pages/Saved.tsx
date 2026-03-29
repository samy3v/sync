import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import './Places.css';

type Place = {
  name: string;
  address: string;
  rating?: number;
  place_id: string;
  types?: string[];
  photos?: string[];
};

const SAVED_DATA_KEY = "savedPlaceData";
const SAVED_IDS_KEY = "savedPlaceIds";

export default function Saved() {
  const [places, setPlaces] = useState<Place[]>([]);

  useEffect(() => {
    try {
      const ids: Record<string, boolean> = JSON.parse(
        localStorage.getItem(SAVED_IDS_KEY) || "{}"
      );
      const data: Record<string, Place> = JSON.parse(
        localStorage.getItem(SAVED_DATA_KEY) || "{}"
      );
      const saved = Object.entries(ids)
        .filter(([_, isSaved]) => isSaved)
        .map(([id]) => data[id])
        .filter(Boolean);
      setPlaces(saved);
    } catch { /* ignore storage errors */ }
  }, []);

  const removeSaved = (placeId: string) => {
    setPlaces(prev => prev.filter(p => p.place_id !== placeId));

    try {
      const ids = JSON.parse(localStorage.getItem(SAVED_IDS_KEY) || "{}");
      delete ids[placeId];
      localStorage.setItem(SAVED_IDS_KEY, JSON.stringify(ids));

      const data = JSON.parse(localStorage.getItem(SAVED_DATA_KEY) || "{}");
      delete data[placeId];
      localStorage.setItem(SAVED_DATA_KEY, JSON.stringify(data));
    } catch { /* ignore storage errors */ }
  };

  return (
    <div className="recommendation-container">
      <Link to="/recommendations" className="saved-button">
        Back to Recommendations
      </Link>

      <h2 style={{ marginTop: '3rem' }}>Saved Locations</h2>

      {places.length === 0 && (
        <p style={{ color: '#666', marginTop: '1rem' }}>
          No saved places yet. Go to recommendations and save some!
        </p>
      )}

      {places.map((place) => (
        <div key={place.place_id} className="place-card">
          {place.photos?.[0] && (
            <img src={place.photos[0]} alt={place.name} className="place-photo" />
          )}
          <div className="place-details">
            <h4>{place.name}</h4>
            <p>{place.address}</p>
            {place.rating && <p>Rating: {place.rating}</p>}
            {place.types && place.types.length > 0 && (
              <p>{place.types.slice(0, 3).join(', ')}</p>
            )}
            <button onClick={() => removeSaved(place.place_id)}>
              Remove
            </button>
          </div>
        </div>
      ))}
    </div>
  );
}
