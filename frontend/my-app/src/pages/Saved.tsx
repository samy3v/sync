import './Places.css';

type Place = {
  name: string;
  type: string;
  openHours: string;
  address: string;
  contact: string;
  imageUrl: string;
};

const savedPlaces: Place[] = [
  {
    name: "Green Grocers",
    type: "Grocery Store",
    openHours: "9 AM - 10 PM",
    address: "456 Oak Ave",
    contact: "555-5678",
    imageUrl: "https://via.placeholder.com/200",
  },
  {
    name: "Sushi World",
    type: "Restaurant",
    openHours: "12 PM - 10 PM",
    address: "222 Ocean Blvd",
    contact: "555-3030",
    imageUrl: "https://via.placeholder.com/200",
  },
  {
    name: "Iron Temple",
    type: "Gym",
    openHours: "5 AM - 11 PM",
    address: "123 Muscle Ln",
    contact: "555-5050",
    imageUrl: "https://via.placeholder.com/200",
  },
  {
    name: "Latte Love",
    type: "Coffee Place",
    openHours: "8 AM - 8 PM",
    address: "303 Steam Ave",
    contact: "555-1111",
    imageUrl: "https://via.placeholder.com/200",
  },
];

export default function Saved() {
  return (
    <div>
      <h2 className="category-section">Saved Locations</h2>
      {savedPlaces.map((place, idx) => (
        <div key={idx} className="place-block">
          <div className="place-info">
            <h3>{place.name}</h3>
            <p><strong>Type:</strong> {place.type}</p>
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
  );
};