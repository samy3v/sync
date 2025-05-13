"""
Firebase Configuration Requirements:

1. Firebase Project Setup:
   - Create a new project at https://console.firebase.google.com/
   - Enable Authentication with Google Sign-in method
   - Set up Firestore Database

2. Required Files:
   - serviceAccountKey.json: Download from Firebase Console
     Path: Project Settings -> Service Accounts -> Generate New Private Key
     Store in backend root directory

3. Environment Variables Needed:
   FIREBASE_API_KEY: Web API Key from Project Settings
   FIREBASE_AUTH_DOMAIN: <project-id>.firebaseapp.com
   FIREBASE_PROJECT_ID: Your project ID
   FIREBASE_STORAGE_BUCKET: <project-id>.appspot.com
   FIREBASE_MESSAGING_SENDER_ID: Found in Project Settings
   FIREBASE_APP_ID: Found in Project Settings

4. Authentication Flow:
   - Currently bypassed in test mode (see require_auth decorator)
   - Production needs:
     a) Frontend: FirebaseAuth.signInWithGoogle()
     b) Backend: Verify Firebase ID tokens
     c) Session management with JWT

5. Firestore Collections Needed:
   - users: Store user profiles and preferences
   - favorites: Store saved locations
   - reviews: Store user reviews and ratings

6. Security Rules:
   - Set up Firestore rules for data access
   - Configure Authentication providers
   - Set up proper CORS and domain restrictions

Note: Current implementation bypasses Firebase in test mode.
For production, remove the TESTING condition in require_auth
and implement proper Firebase token verification.
"""

from flask import Blueprint, request, jsonify, current_app
from backend.services.google_maps import (
    get_place_details,
    search_places,
    get_user_search_history,
    get_place_recommendations,
    calculate_distances,
    geocode_address,
    get_place_photo_url,
    get_place_reviews,
    get_place_popularity,
    get_place_types,
    get_place_opening_hours,
    get_place_rating,
    get_place_website,
    get_place_address,
    get_place_phone_number,
    get_place_price_level,
    get_place_user_ratings_total,
    get_place_geometry,
    get_place_plus_code,
    get_place_url,
    get_place_reviews_summary,
    get_place_photos,
    get_place_attributions,
    get_place_editorial_summary,
    get_place_reservable,
    get_place_delivery,
    get_place_dine_in,
    get_place_takeout,
    get_place_serves_vegetarian_food,
    get_place_serves_vegan_food,
    get_place_serves_gluten_free_food,
    get_place_serves_halal_food,
    get_place_serves_kosher_food,
    get_place_serves_alcohol,
    get_place_serves_beer,
    get_place_serves_wine,
    get_place_serves_breakfast,
    get_place_serves_lunch,
    get_place_serves_dinner,
    get_place_serves_coffee,
    get_place_serves_dessert,
    get_place_serves_late_night_food,
    get_place_serves_small_plates,
    get_place_serves_organic_food,
    get_place_serves_locally_sourced_food,
    get_place_serves_family_style_food,
    get_place_serves_kids_menu,
    get_place_serves_buffet,
    get_place_serves_catering,
    get_place_serves_counter_service,
    get_place_serves_outdoor_seating,
    get_place_serves_private_dining,
    get_place_serves_reservations,
    get_place_serves_takeaway,
    get_place_serves_waiter_service,
    get_place_serves_wheelchair_accessible,
    get_place_serves_wifi,
    get_place_serves_parking,
    get_place_serves_credit_cards,
    get_place_serves_delivery,
    get_place_serves_drive_through,
    get_place_serves_good_for_groups,
    get_place_serves_good_for_kids,
    get_place_serves_good_for_late_night,
    get_place_serves_good_for_dessert,
    get_place_serves_good_for_breakfast,
    get_place_serves_good_for_lunch,
    get_place_serves_good_for_dinner,
    get_place_serves_good_for_coffee,
    get_place_serves_good_for_vegetarians,
    get_place_serves_good_for_vegans,
    get_place_serves_good_for_gluten_free,
    get_place_serves_good_for_halal,
    get_place_serves_good_for_kosher,
    get_place_serves_good_for_alcohol,
    get_place_serves_good_for_beer,
    get_place_serves_good_for_wine,
    get_place_serves_good_for_buffet,
    get_place_serves_good_for_catering,
    get_place_serves_good_for_counter_service,
    get_place_serves_good_for_outdoor_seating,
    get_place_serves_good_for_private_dining,
    get_place_serves_good_for_reservations,
    get_place_serves_good_for_takeaway,
    get_place_serves_good_for_waiter_service,
    get_place_serves_good_for_wheelchair_accessible,
    get_place_serves_good_for_wifi,
    get_place_serves_good_for_parking,
    get_place_serves_good_for_credit_cards,
    get_place_serves_good_for_drive_through,
    get_place_serves_good_for_groups,
    get_place_serves_good_for_kids,
    get_place_serves_good_for_late_night,
    get_place_serves_good_for_small_plates,
    get_place_serves_good_for_family_style,
    get_place_serves_good_for_kids_menu,
    get_place_serves_good_for_organic,
    get_place_serves_good_for_locally_sourced,
)
from backend.services.auth import GoogleAuthManager
from functools import wraps
from jose import jwt
import os

location_routes = Blueprint('location_routes', __name__)
auth_manager = GoogleAuthManager()

def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        # Skip authentication in test mode
        if current_app.config.get('TESTING'):
            return f(*args, **kwargs)
            
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return jsonify({'error': 'No authorization header'}), 401
        
        try:
            token = auth_header.split(' ')[1]
            # Verify the token (you'd implement this based on your auth strategy)
            # This is a placeholder for token verification
            decoded = jwt.decode(
                token,
                os.getenv('JWT_SECRET_KEY'),
                algorithms=['HS256']
            )
            request.user = decoded
            return f(*args, **kwargs)
        except Exception as e:
            return jsonify({'error': str(e)}), 401
    return decorated

@location_routes.route('/auth/url', methods=['GET'])
def get_auth_url():
    """Get Google OAuth2 authorization URL"""
    auth_url = auth_manager.get_auth_url()
    return jsonify({'auth_url': auth_url})

@location_routes.route('/auth/callback', methods=['POST'])
def auth_callback():
    """Handle OAuth2 callback and return user credentials"""
    code = request.json.get('code')
    if not code:
        return jsonify({'error': 'No authorization code provided'}), 400
    
    try:
        credentials = auth_manager.get_credentials(code)
        # Here you would typically create a session or JWT for the user
        # This is a placeholder for actual token creation
        token = jwt.encode(
            {'sub': 'user_id', 'credentials': credentials.to_json()},
            os.getenv('JWT_SECRET_KEY'),
            algorithm='HS256'
        )
        return jsonify({'token': token})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@location_routes.route('/places/search', methods=['GET'])
@require_auth
def search():
    """Search for places"""
    query = request.args.get('query')
    location = request.args.get('location')
    radius = int(request.args.get('radius', 20))
    
    if not query:
        return jsonify({'error': 'Query parameter is required'}), 400
    
    results = search_places(query, location, radius)
    return jsonify({'results': results})

@location_routes.route('/places/<place_id>', methods=['GET'])
@require_auth
def get_place(place_id):
    """Get details for a specific place"""
    details = get_place_details(place_id)
    return jsonify({'details': details})

@location_routes.route('/recommendations', methods=['POST'])
@require_auth
def get_recommendations():
    """Get place recommendations based on preferences"""
    data = request.json
    preferences = data.get('preferences')
    location = data.get('location')
    radius = data.get('radius', 5000)
    
    if not preferences or not location:
        return jsonify({'error': 'Preferences and location are required'}), 400
    
    recommendations = get_place_recommendations(preferences, location, radius)
    return jsonify({'recommendations': recommendations})

@location_routes.route('/history', methods=['GET'])
@require_auth
def get_history():
    """Get user's search history"""
    credentials = auth_manager.refresh_credentials(request.user['credentials'])
    history = get_user_search_history(credentials)
    return jsonify({'history': history})

@location_routes.route('/distances', methods=['POST'])
@require_auth
def calculate_route_distances():
    """Calculate distances between locations"""
    data = request.json
    origin = data.get('origin')
    destinations = data.get('destinations')
    
    if not origin or not destinations:
        return jsonify({'error': 'Origin and destinations are required'}), 400
    
    distances = calculate_distances(origin, destinations)
    return jsonify({'distances': distances})

@location_routes.route('/geocode', methods=['GET'])
@require_auth
def geocode():
    """Convert address to coordinates"""
    address = request.args.get('address')
    if not address:
        return jsonify({'error': 'Address parameter is required'}), 400
    
    location = geocode_address(address)
    return jsonify({'location': location})
