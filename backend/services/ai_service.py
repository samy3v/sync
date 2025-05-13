"""
AI service for analyzing user preferences and generating recommendations using Google's Gemini.
"""
import os
import json
from typing import Dict, List, Optional
import google.generativeai as genai
from functools import lru_cache
from .cache import cache

# Configure Gemini
genai.configure(api_key=os.getenv('GEMINI_API_KEY'))
model = genai.GenerativeModel('gemini-1.5-flash')  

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

    Return ONLY a JSON object with these exact keys and appropriate values:
    {{
        "preferred_place_types": ["type1", "type2", "type3"],
        "price_range": "$$",
        "preferred_cuisines": ["cuisine1", "cuisine2"],
        "ambiance_preferences": ["ambiance1", "ambiance2"],
        "typical_visit_times": ["time1", "time2"],
        "location_preferences": ["location1", "location2"],
        "rating_threshold": 4.0
    }}
    """
    return prompt.format(
        history=json.dumps(history, indent=2),
        favorites=json.dumps(favorites, indent=2)
    )

@cache.memoize(timeout=3600)  # Cache for 1 hour
def analyze_user_preferences(
    search_history: List[Dict],
    favorite_places: List[Dict]
) -> Dict:
    """
    Analyze user's search history and favorites to create a preference profile.
    Uses Gemini to understand patterns and preferences.
    """
    try:
        prompt = create_analysis_prompt(search_history, favorite_places)
        response = model.generate_content(prompt)
        
        # Extract JSON from the response
        response_text = response.text.strip()
        if response_text.startswith('```json'):
            response_text = response_text[7:-3]  # Remove ```json and ``` markers
        elif response_text.startswith('```'):
            response_text = response_text[3:-3]  # Remove ``` markers
        
        # Parse the JSON response
        preferences = json.loads(response_text)
        return preferences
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

    Return ONLY a JSON object with these exact keys and appropriate values:
    {{
        "recommended_searches": ["search1", "search2", "search3"],
        "place_types": ["type1", "type2", "type3"],
        "areas_to_explore": ["area1", "area2", "area3"],
        "local_adaptations": ["adaptation1", "adaptation2", "adaptation3"]
    }}
    """
    return prompt.format(
        location=new_location,
        preferences=json.dumps(preferences, indent=2)
    )

@cache.memoize(timeout=3600)  # Cache for 1 hour
def generate_location_recommendations(
    preferences: Dict,
    new_location: str
) -> Dict:
    """
    Generate personalized recommendations for places in a new location
    based on user preferences.
    """
    try:
        prompt = create_recommendation_prompt(preferences, new_location)
        response = model.generate_content(prompt)
        
        # Extract JSON from the response
        response_text = response.text.strip()
        if response_text.startswith('```json'):
            response_text = response_text[7:-3]  # Remove ```json and ``` markers
        elif response_text.startswith('```'):
            response_text = response_text[3:-3]  # Remove ``` markers
        
        # Parse the JSON response
        recommendations = json.loads(response_text)
        return recommendations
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
        {json.dumps(place_details, indent=2)}
        
        Focus on what makes it unique and why it matches the user's preferences.
        Keep it concise (max 2 paragraphs) but informative.
        """
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        print(f"Error generating place description: {e}")
        return ""
