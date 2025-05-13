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

type RecommendationResponse = {
  recommended_searches: string[];
  place_types: string[];
  areas_to_explore: string[];
  local_adaptations: string[];
};

const STORAGE_KEY = "heartedPlaces";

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
      const json = localStorage.getItem(STORAGE_KEY);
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
    console.log("State updated:", {
      recommendedSearches,
      areasToExplore,
      localTips,
      placeTypes
    });
  }, [recommendedSearches, areasToExplore, localTips, placeTypes]);

  useEffect(() => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(savedPlaces));
  }, [savedPlaces]);

  useEffect(() => {
    if (successMessage) {
      const timer = setTimeout(() => {
        setSuccessMessage(null);
      }, 5000);
      return () => clearTimeout(timer);
    }
  }, [successMessage]);

  useEffect(() => {
    console.log("Recommendations state updated:", recommendations);
  }, [recommendations]);

  const toggleHeart = (placeId: string) => {
    setSavedPlaces(prev => ({
      ...prev,
      [placeId]: !prev[placeId],
    }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!city.trim()) return;

    setLoading(true);
    setError(null);
    try {
      const profileResponse = await fetch("http://localhost:5000/profile/test_user");
      if (!profileResponse.ok) {
        throw new Error("Failed to get user profile");
      }
      const profile = await profileResponse.json();

      const response = await fetch("http://localhost:5000/recommend", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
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

      const responseText = await response.text();
      console.log("Raw response text:", responseText);

      const data = JSON.parse(responseText);
      console.log("Parsed response data:", data);

      // Extract recommendations from the response
      const recommendations = data.recommendations || {};
      console.log("Recommendations:", recommendations);

      // Update states with the correct data
      setRecommendedSearches(recommendations.recommended_searches || []);
      setAreasToExplore(recommendations.areas_to_explore || []);
      setLocalTips(recommendations.local_adaptations || []);
      setPlaceTypes(recommendations.place_types || []);

      console.log("State after update:", {
        recommendedSearches: recommendations.recommended_searches,
        areasToExplore: recommendations.areas_to_explore,
        localTips: recommendations.local_adaptations,
        placeTypes: recommendations.place_types
      });

      // Force a re-render
      setTimeout(() => {
        console.log("State after timeout:", {
          recommendedSearches,
          areasToExplore,
          localTips,
          placeTypes
        });
      }, 100);
    } catch (err: any) {
      console.error("Error fetching recommendations:", err);
      setError(err.message || "Failed to get recommendations");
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
        <div className="success-message">
          {successMessage}
        </div>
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
                {place.rating && <p>⭐ {place.rating}</p>}
                <button onClick={() => toggleHeart(place.place_id)}>
                  {savedPlaces[place.place_id] ? "💖" : "🤍"}
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
