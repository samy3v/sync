"""
AI service for analyzing user preferences and generating recommendations using Google's Gemini.
"""
import os
from typing import Dict, List, Optional
import google.generativeai as genai
from functools import lru_cache
from .cache import cache

# Configure Gemini
genai.configure(api_key=os.getenv('GEMINI_API_KEY'))
model = genai.GenerativeModel('gemini-pro')

def create_analysis_prompt(history: List[Dict], favorites: List[Dict]) -> str:
    """Create a prompt for Gemini to analyze user preferences."""
    prompt = """
    Analyze the following user's Google Maps search history and favorite places to create a detailed preference profile.
    Focus on:
    1. Preferred types of places (restaurants, cafes, parks, etc.)
    2. Price ranges they typically choose
    3. Common features in their favorite places (ambiance, ratings, etc.)
    4. Time patterns (when they visit certain places)
    5. Location patterns (areas they frequent)

    Search History:
    {history}

    Favorite Places:
    {favorites}

    Format the response as a JSON object with these keys:
    {
        "preferred_place_types": [],
        "price_range": "",
        "preferred_cuisines": [],
        "ambiance_preferences": [],
        "typical_visit_times": [],
        "location_preferences": [],
        "rating_threshold": 0.0
    }
    """
    return prompt.format(
        history=str(history),
        favorites=str(favorites)
    )

@cache.memoize(timeout=3600)  # Cache for 1 hour
async def analyze_user_preferences(
    search_history: List[Dict],
    favorite_places: List[Dict]
) -> Dict:
    """
    Analyze user's search history and favorites to create a preference profile.
    Uses Gemini to understand patterns and preferences.
    """
    try:
        prompt = create_analysis_prompt(search_history, favorite_places)
        response = await model.generate_content(prompt)
        
        # Parse the JSON response from Gemini
        preferences = response.text
        return eval(preferences)  # Convert string to dict
    except Exception as e:
        print(f"Error analyzing preferences: {e}")
        return {
            "preferred_place_types": [],
            "price_range": "$$",
            "preferred_cuisines": [],
            "ambiance_preferences": [],
            "typical_visit_times": [],
            "location_preferences": [],
            "rating_threshold": 4.0
        }

def create_recommendation_prompt(preferences: Dict, new_location: str) -> str:
    """Create a prompt for Gemini to generate location-specific recommendations."""
    prompt = """
    Based on the user's preferences, suggest specific types of places they should look for in {location}.
    Consider local specialties and unique features of {location} while matching their preferences.

    User Preferences:
    {preferences}

    Format the response as a JSON object with these keys:
    {
        "recommended_searches": [],  # List of search terms
        "place_types": [],  # Specific Google Places types
        "areas_to_explore": [],  # Neighborhoods or areas
        "local_adaptations": []  # How their preferences map to local options
    }
    """
    return prompt.format(
        location=new_location,
        preferences=str(preferences)
    )

@cache.memoize(timeout=3600)  # Cache for 1 hour
async def generate_location_recommendations(
    preferences: Dict,
    new_location: str
) -> Dict:
    """
    Generate personalized recommendations for places in a new location
    based on user preferences.
    """
    try:
        prompt = create_recommendation_prompt(preferences, new_location)
        response = await model.generate_content(prompt)
        
        # Parse the JSON response
        recommendations = response.text
        return eval(recommendations)  # Convert string to dict
    except Exception as e:
        print(f"Error generating recommendations: {e}")
        return {
            "recommended_searches": [],
            "place_types": [],
            "areas_to_explore": [],
            "local_adaptations": []
        }

@lru_cache(maxsize=100)
def get_place_description(place_details: Dict) -> str:
    """
    Generate a natural language description of a place using Gemini.
    Cached to avoid repeated API calls for the same place.
    """
    try:
        prompt = f"""
        Create a natural, engaging description of this place based on its details:
        {str(place_details)}
        
        Focus on what makes it unique and why it matches the user's preferences.
        Keep it concise (max 2 paragraphs) but informative.
        """
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        print(f"Error generating place description: {e}")
        return ""
