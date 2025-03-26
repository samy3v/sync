import googlemaps
import os
from dotenv import load_dotenv
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from .cache import cached_response
from typing import List, Dict, Any
import json

load_dotenv()

gmaps = googlemaps.Client(key=os.getenv("GOOGLE_MAPS_API_KEY"))

@cached_response(timeout=3600)  # Cache for 1 hour
def get_place_details(place_id: str) -> Dict[str, Any]:
    """Get detailed information about a specific place"""
    try:
        place_details = gmaps.place(place_id=place_id)
        return place_details.get('result', {})
    except Exception as e:
        print(f"Error getting place details: {e}")
        return {}

@cached_response(timeout=3600)
def search_places(query: str, location: str = None, radius: int = 20) -> List[Dict[str, Any]]:
    """Search for places based on query and location"""
    try:
        results = gmaps.places(query=query, location=location, radius=radius)
        return results.get('results', [])
    except Exception as e:
        print(f"Error searching places: {e}")
        return []

def get_user_search_history(credentials: Credentials) -> List[Dict[str, Any]]:
    """
    Retrieve user's Google Maps search history
    Args:
        credentials: Valid Google OAuth2 credentials
    """
    try:
        # Build the People API service
        service = build('people', 'v1', credentials=credentials)
        
        # Get the user's search history
        results = service.people().get(
            resourceName='people/me',
            personFields='metadata,locations'
        ).execute()
        
        # Extract and format the location history
        locations = results.get('locations', [])
        return [
            {
                'place_id': loc.get('metadata', {}).get('source', {}).get('id'),
                'timestamp': loc.get('metadata', {}).get('source', {}).get('updateTime'),
                'type': loc.get('type', ''),
                'value': loc.get('value', '')
            }
            for loc in locations if loc.get('metadata', {}).get('source', {}).get('type') == 'PLACE_SEARCH'
        ]
    except Exception as e:
        print(f"Error retrieving search history: {e}")
        return []

@cached_response(timeout=1800)  # Cache for 30 minutes
def get_place_recommendations(preferences: Dict[str, List[str]], location: str, radius: int = 5000) -> List[Dict[str, Any]]:
    """
    Get place recommendations based on user preferences
    
    Args:
        preferences: Dict containing user preferences (e.g., {'restaurant': ['italian', 'japanese']})
        location: String containing latitude,longitude
        radius: Search radius in meters
    """
    try:
        recommendations = []
        
        for category, subcategories in preferences.items():
            # Combine all subcategories with OR for broader search
            keyword = ' OR '.join(subcategories)
            
            # Search for places of this category type with the combined keywords
            results = gmaps.places_nearby(
                location=location,
                radius=radius,
                type=category,
                keyword=keyword
            )
            
            recommendations.extend(results.get('results', []))
            
        return recommendations
    except Exception as e:
        print(f"Error getting recommendations: {e}")
        return []

@cached_response(timeout=3600)
def calculate_distances(origin: str, destinations: List[str]) -> List[Dict[str, Any]]:
    """Calculate distances between locations"""
    try:
        matrix = gmaps.distance_matrix(
            origins=[origin],
            destinations=destinations,
            mode="driving",
            units="imperial"
        )
        return matrix.get('rows', [{}])[0].get('elements', [])
    except Exception as e:
        print(f"Error calculating distances: {e}")
        return []

@cached_response(timeout=86400)  # Cache for 24 hours
def geocode_address(address: str) -> Dict[str, Any]:
    """Convert address to coordinates"""
    try:
        result = gmaps.geocode(address)
        if result:
            location = result[0]['geometry']['location']
            return {
                'lat': location['lat'],
                'lng': location['lng'],
                'formatted_address': result[0]['formatted_address']
            }
        return {}
    except Exception as e:
        print(f"Error geocoding address: {e}")
        return {}
