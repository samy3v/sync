import sys
import os
import json

from backend.scripts import takeout_parser
from backend.services.ai_service import analyze_user_preferences, generate_location_recommendations

def analyze_and_recommend(takeout_path, new_city):
    print(f"Parsing Takeout from: {takeout_path}")
    user_profile = takeout_parser.main(takeout_path)
    
    if not user_profile:
        print("No user profile generated from takeout data")
        return {"recommendations": [], "message": "No user data available"}

    # Extract places and favorites from the user profile
    history = user_profile.get("places", [])
    favorites = user_profile.get("favorites", {}).get("favorite_places", [])

    print("\nCalling Gemini to analyze preferences...")
    preferences = analyze_user_preferences(history, favorites)
    print(json.dumps(preferences, indent=2))

    print(f"\nGenerating recommendations for {new_city}...")
    recommendations = generate_location_recommendations(preferences, new_city)
    print(json.dumps(recommendations, indent=2))
    
    return {
        "recommendations": recommendations,
        "message": f"Found {len(recommendations)} recommendations for {new_city}"
    }

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python -m backend.scripts.analyze_n_rec <takeout_path> <new_city>")
    else:
        analyze_and_recommend(sys.argv[1], sys.argv[2])