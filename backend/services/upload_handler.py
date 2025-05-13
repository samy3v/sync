from backend.services.takeout_parser import parse_location
from backend.services.ai_service import analyze_user_preferences
from firebase_admin import firestore
from backend.firebase.firestore import db
import asyncio

def process_takeout_upload(uid: str, filepath: str) -> int:
    # Step 1: Extract visited places
    visited = parse_location(filepath)

    # Step 2: Generate a preference profile
    preferences = analyze_user_preferences(visited, [])
    print("User Preferences:", preferences)

    # Step 3: Store to Firestore (optional)
    db.collection("users").document(uid).set({
        "preferences": preferences,
        "visited": visited
    }, merge=True)

    return len(visited)