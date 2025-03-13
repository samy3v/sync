import googlemaps
import os
from dotenv import load_dotenv

load_dotenv()

gmaps = googlemaps.Client(key=os.getenv("GOOGLE_MAPS_API_KEY"))

def get_place_details(place_id: str):
    try:
        place_details = gmaps.place(place_id=place_id)
        return place_details.get('result', {})
    except Exception as e:
        print(f"WE CANNOT GET THE PLACE DETAILS: {e}")
        return {}

def search_places(query: str, location: str = None, radius: int = 20) -> list:
    try:
        results = gmaps.places(query=query, location=location, radius=radius)
        return results.get('results', [])
    except Exception as e:
        print(f"Error when searching places: {e}")
        return []
