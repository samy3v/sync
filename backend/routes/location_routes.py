from flask import Blueprint, request, jsonify, current_app
from backend.services.google_maps import (
    get_place_details,
    search_places,
    get_user_search_history,
    get_place_recommendations,
    calculate_distances,
    geocode_address,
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
        if current_app.config.get('TESTING'):
            return f(*args, **kwargs)

        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return jsonify({'error': 'No authorization header'}), 401

        try:
            token = auth_header.split(' ')[1]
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
    auth_url = auth_manager.get_auth_url()
    return jsonify({'auth_url': auth_url})

@location_routes.route('/auth/callback', methods=['POST'])
def auth_callback():
    code = request.json.get('code')
    if not code:
        return jsonify({'error': 'No authorization code provided'}), 400

    try:
        credentials = auth_manager.get_credentials(code)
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
    details = get_place_details(place_id)
    return jsonify({'details': details})

@location_routes.route('/recommendations', methods=['POST'])
@require_auth
def get_recommendations():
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
    credentials = auth_manager.refresh_credentials(request.user['credentials'])
    history = get_user_search_history(credentials)
    return jsonify({'history': history})

@location_routes.route('/distances', methods=['POST'])
@require_auth
def calculate_route_distances():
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
    address = request.args.get('address')
    if not address:
        return jsonify({'error': 'Address parameter is required'}), 400

    location = geocode_address(address)
    return jsonify({'location': location})
