import os
import requests
from typing import List, Dict, Any

def get_recommendations(city: str, preferences: Dict[str, Any], visited: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Get place recommendations for a city based on user preferences and visited places.
    Uses Google Places API to find relevant places.
    """
    api_key = os.getenv('GOOGLE_MAPS_API_KEY')
    if not api_key:
        raise ValueError("Google Maps API key not found")

    # Default place types to search for
    default_types = [
        'restaurant', 'cafe', 'bar', 'museum', 'park',
        'tourist_attraction', 'shopping_mall', 'art_gallery',
        'library', 'movie_theater', 'aquarium', 'zoo'
    ]

    # Get place types from preferences
    preferred_types = []
    
    # Add types from preferences
    if isinstance(preferences, dict):
        if 'favorite_places' in preferences:
            for place in preferences['favorite_places']:
                if isinstance(place, dict) and 'types' in place:
                    preferred_types.extend(place['types'])
    
    # Add types from visited places
    if isinstance(visited, list):
        for place in visited:
            if isinstance(place, dict) and 'types' in place:
                preferred_types.extend(place['types'])
    
    # Remove duplicates
    preferred_types = list(set(preferred_types))
    
    # If no preferences found, use default types
    if not preferred_types:
        preferred_types = default_types

    recommendations = []
    
    for place_type in preferred_types:
        # Search for places of this type in the city
        url = f"https://maps.googleapis.com/maps/api/place/textsearch/json"
        params = {
            'query': f"{place_type} in {city}",
            'key': api_key,
            'type': place_type
        }
        
        try:
            response = requests.get(url, params=params)
            if response.status_code != 200:
                continue

            data = response.json()
            if data['status'] != 'OK':
                continue

            # Process each place
            for place in data.get('results', []):
                # Skip if we've already visited this place
                if isinstance(visited, list) and any(v.get('place_id') == place['place_id'] for v in visited):
                    continue

                # Get more details about the place
                details_url = "https://maps.googleapis.com/maps/api/place/details/json"
                details_params = {
                    'place_id': place['place_id'],
                    'fields': 'name,formatted_address,rating,types,photos',
                    'key': api_key
                }
                
                details_response = requests.get(details_url, params=details_params)
                if details_response.status_code != 200:
                    continue

                details = details_response.json()
                if details['status'] != 'OK':
                    continue

                place_details = details['result']
                
                # Format the recommendation
                recommendation = {
                    'place_id': place['place_id'],
                    'name': place_details.get('name', ''),
                    'address': place_details.get('formatted_address', ''),
                    'rating': place_details.get('rating'),
                    'types': place_details.get('types', []),
                    'photos': [
                        f"https://maps.googleapis.com/maps/api/place/photo?maxwidth=400&photoreference={photo['photo_reference']}&key={api_key}"
                        for photo in place_details.get('photos', [])[:1]  # Get first photo only
                    ]
                }
                
                recommendations.append(recommendation)

                # Limit to 20 recommendations total
                if len(recommendations) >= 20:
                    break

            if len(recommendations) >= 20:
                break

        except Exception as e:
            print(f"Error processing place type {place_type}: {e}")
            continue

    return recommendations 