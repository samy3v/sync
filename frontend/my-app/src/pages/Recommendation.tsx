import React, { useState, useEffect } from "react";
import { Link, useLocation } from "react-router-dom";
import "./Places.css";

type Place = {
  name: string;
  address: string;
  rating?: number;
  place_id: string;
  types?: string[];
  photos?: string[];
};

const SAVED_IDS_KEY = "savedPlaceIds";
const SAVED_DATA_KEY = "savedPlaceData";

export default function Recommendation() {
  const location = useLocation();
  const [city, setCity] = useState("");
  const [recommendations, setRecommendations] = useState<Place[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(
    location.state?.message || null
  );
  const [savedPlaces, setSavedPlaces] = useState<Record<string, boolean>>(() => {
    try {
      const json = localStorage.getItem(SAVED_IDS_KEY);
      return json ? JSON.parse(json) : {};
    } catch {
      return {};
    }
  });

  const [recommendedSearches, setRecommendedSearches] = useState<string[]>([]);
  const [areasToExplore, setAreasToExplore] = useState<string[]>([]);
  const [localTips, setLocalTips] = useState<string[]>([]);
  const [placeTypes, setPlaceTypes] = useState<string[]>([]);

  useEffect(() => {
    localStorage.setItem(SAVED_IDS_KEY, JSON.stringify(savedPlaces));
  }, [savedPlaces]);

  useEffect(() => {
    if (successMessage) {
      const timer = setTimeout(() => setSuccessMessage(null), 5000);
      return () => clearTimeout(timer);
    }
  }, [successMessage]);

  const toggleHeart = (place: Place) => {
    const isSaved = savedPlaces[place.place_id];
    setSavedPlaces(prev => ({
      ...prev,
      [place.place_id]: !isSaved,
    }));

    try {
      const existing: Record<string, Place> = JSON.parse(
        localStorage.getItem(SAVED_DATA_KEY) || "{}"
      );
      if (isSaved) {
        delete existing[place.place_id];
      } else {
        existing[place.place_id] = place;
      }
      localStorage.setItem(SAVED_DATA_KEY, JSON.stringify(existing));
    } catch { /* ignore storage errors */ }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!city.trim()) return;

    setLoading(true);
    setError(null);
    try {
      const profileResponse = await fetch(`${process.env.REACT_APP_API_URL}/profile/test_user`);
      if (!profileResponse.ok) {
        throw new Error("Failed to get user profile");
      }
      const profile = await profileResponse.json();

      const response = await fetch(`${process.env.REACT_APP_API_URL}/recommend`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          city: city.trim(),
          path: "test_user",
          preferences: profile.preferences || {},
          visited: profile.places || []
        }),
      });

      if (!response.ok) {
        throw new Error("Failed to get recommendations");
      }

      const data = await response.json();
      const recs = data.recommendations || {};

      setRecommendedSearches(recs.recommended_searches || []);
      setAreasToExplore(recs.areas_to_explore || []);
      setLocalTips(recs.local_adaptations || []);
      setPlaceTypes(recs.place_types || []);
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to get recommendations";
      setError(message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="recommendation-container">
      <Link to="/saved" className="saved-button" aria-label="Go to Saved">
        Saved
      </Link>

      {successMessage && (
        <div className="success-message">{successMessage}</div>
      )}

      <form onSubmit={handleSubmit} className="city-form">
        <div className="input-group">
          <input
            type="text"
            value={city}
            onChange={(e) => setCity(e.target.value)}
            placeholder="Enter a city name"
            className="city-input"
          />
          <button type="submit" disabled={loading} className="search-button">
            {loading ? "Searching..." : "Get Recommendations"}
          </button>
        </div>
      </form>

      {error && <div className="error-message">{error}</div>}

      <div className="recommendations-section">
        <h2>Suggestions for {city}</h2>

        {recommendedSearches.length > 0 && (
          <div className="recommendation-category">
            <h3>Recommended Searches</h3>
            <div className="tags-container">
              {recommendedSearches.map((search, index) => (
                <span key={index} className="tag">{search}</span>
              ))}
            </div>
          </div>
        )}

        {areasToExplore.length > 0 && (
          <div className="recommendation-category">
            <h3>Areas to Explore</h3>
            <div className="tags-container">
              {areasToExplore.map((area, index) => (
                <span key={index} className="tag">{area}</span>
              ))}
            </div>
          </div>
        )}

        {localTips.length > 0 && (
          <div className="recommendation-category">
            <h3>Local Tips</h3>
            <div className="tags-container">
              {localTips.map((tip, index) => (
                <span key={index} className="tag">{tip}</span>
              ))}
            </div>
          </div>
        )}

        {placeTypes.length > 0 && (
          <div className="recommendation-category">
            <h3>Recommended Place Types</h3>
            <div className="tags-container">
              {placeTypes.map((type, index) => (
                <span key={index} className="tag">{type}</span>
              ))}
            </div>
          </div>
        )}
      </div>

      {recommendations.length > 0 && (
        <div className="recommendations-section">
          <h2>Top Places</h2>
          {recommendations.map((place) => (
            <div key={place.place_id} className="place-card">
              {place.photos?.[0] && (
                <img src={place.photos[0]} alt={place.name} className="place-photo" />
              )}
              <div className="place-details">
                <h4>{place.name}</h4>
                <p>{place.address}</p>
                {place.rating && <p>Rating: {place.rating}</p>}
                <button onClick={() => toggleHeart(place)}>
                  {savedPlaces[place.place_id] ? "Saved" : "Save"}
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
