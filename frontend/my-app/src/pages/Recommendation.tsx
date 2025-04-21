import React, { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import "./Places.css";

type Place = {
  name: string;
  openHours: string;
  address: string;
  contact: string;
  imageUrl: string;
};

type PlaceCategory = {
  type: string;
  places: Place[];
};

const data: PlaceCategory[] = [
  {
    type: "Grocery Stores",
    places: [
      {
        name: "Fresh Market",
        openHours: "8 AM - 9 PM",
        address: "123 Main St",
        contact: "555-1234",
        imageUrl: "https://via.placeholder.com/200",
      },
      {
        name: "Green Grocers",
        openHours: "9 AM - 10 PM",
        address: "456 Oak Ave",
        contact: "555-5678",
        imageUrl: "https://via.placeholder.com/200",
      },
      {
        name: "Organic Mart",
        openHours: "7 AM - 8 PM",
        address: "789 Pine Rd",
        contact: "555-9101",
        imageUrl: "https://via.placeholder.com/200",
      },
    ],
  },
  {
    type: "Restaurants",
    places: [
      {
        name: "Pasta Palace",
        openHours: "11 AM - 11 PM",
        address: "111 Italian St",
        contact: "555-2020",
        imageUrl: "https://via.placeholder.com/200",
      },
      {
        name: "Sushi World",
        openHours: "12 PM - 10 PM",
        address: "222 Ocean Blvd",
        contact: "555-3030",
        imageUrl: "https://via.placeholder.com/200",
      },
      {
        name: "Burger Barn",
        openHours: "10 AM - 12 AM",
        address: "333 Grill Ave",
        contact: "555-4040",
        imageUrl: "https://via.placeholder.com/200",
      },
    ],
  },
  {
    type: "Gyms",
    places: [
      {
        name: "Iron Temple",
        openHours: "5 AM - 11 PM",
        address: "123 Muscle Ln",
        contact: "555-5050",
        imageUrl: "https://via.placeholder.com/200",
      },
      {
        name: "Cardio Central",
        openHours: "6 AM - 10 PM",
        address: "456 Fit St",
        contact: "555-6060",
        imageUrl: "https://via.placeholder.com/200",
      },
      {
        name: "Wellness Hub",
        openHours: "7 AM - 9 PM",
        address: "789 Healthy Way",
        contact: "555-7070",
        imageUrl: "https://via.placeholder.com/200",
      },
    ],
  },
  {
    type: "Coffee Places",
    places: [
      {
        name: "Daily Brew",
        openHours: "6 AM - 6 PM",
        address: "101 Bean St",
        contact: "555-8080",
        imageUrl: "https://via.placeholder.com/200",
      },
      {
        name: "Espresso Lane",
        openHours: "7 AM - 7 PM",
        address: "202 Roast Rd",
        contact: "555-9090",
        imageUrl: "https://via.placeholder.com/200",
      },
      {
        name: "Latte Love",
        openHours: "8 AM - 8 PM",
        address: "303 Steam Ave",
        contact: "555-1111",
        imageUrl: "https://via.placeholder.com/200",
      },
    ],
  },
];

const STORAGE_KEY = "heartedPlaces";

export default function Recommendation() {
  const [savedPlaces, setSavedPlaces] = useState<Record<string, boolean>>(() => {
    try {
      const json = localStorage.getItem(STORAGE_KEY);
      return json ? JSON.parse(json) : {};
    } catch {
      return {};
    }
  });

  useEffect(() => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(savedPlaces));
  }, [savedPlaces]);

  const toggleHeart = (name: string) => {
    setSavedPlaces(prev => ({
      ...prev,
      [name]: !prev[name],
    }));
  };

  return (
    <div className="recommendation-container">
      <Link to="/saved" className="saved-button" aria-label="Go to Saved">
        Saved
      </Link>

      {data.map(category => (
        <div key={category.type} className="category-section">
          <h2>{category.type}</h2>
          {category.places.map(place => (
            <div key={place.name} className="place-block">
              {/* per‑item heart button */}
              <button
                className={`heart-button ${savedPlaces[place.name] ? "saved" : ""}`}
                onClick={() => toggleHeart(place.name)}
                aria-label={savedPlaces[place.name] ? "Unsave" : "Save"}
              >
                {savedPlaces[place.name] ? "♥" : "♡"}
              </button>

              <div className="place-info">
                <h3>{place.name}</h3>
                <p><strong>Hours:</strong> {place.openHours}</p>
                <p><strong>Address:</strong> {place.address}</p>
                <p><strong>Contact:</strong> {place.contact}</p>
              </div>
              <div className="place-image">
                <img src={place.imageUrl} alt={place.name} />
              </div>
            </div>
          ))}
        </div>
      ))}
    </div>
  );
}