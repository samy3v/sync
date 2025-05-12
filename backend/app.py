from dotenv import load_dotenv
load_dotenv()

# IMPORT THE NECESSARY LIBRARIES
from flask import Flask, request, jsonify

#ALLOWS FRONTEND/BACKEND COMMUNICATION
from flask_cors import CORS 

#GOOGLE MAPS 
from services.google_maps import get_place_details, search_places
from services.cache import cache
from routes.location_routes import location_routes
from routes.takeout_routes import takeout_routes
from routes.location_share_routes import location_share_routes

import os 

def create_app(testing=False):
    app = Flask(__name__)
    
    # Configure CORS (bulletproof for local dev)
    CORS(app, resources={r"/*": {
        "origins": ["http://localhost:3000"],
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"]
    }})
    
    # Initialize Firebase Admin SDK only in non-testing mode
    if not testing:
        import firebase_admin  
        from firebase_admin import auth, credentials
        from firebase.auth import create_user, get_user_by_email
        from firebase.firestore import save_user_profile, get_user_profile
        
        cred = credentials.Certificate('firebase\serviceAccountkey.json')
        try:
            firebase_admin.initialize_app(cred)
        except ValueError:
            # App already initialized
            pass
    
    # Initialize cache with appropriate configuration
    if testing:
        app.config['CACHE_TYPE'] = 'SimpleCache'
    else:
        app.config['CACHE_TYPE'] = 'redis'
        app.config['CACHE_REDIS_URL'] = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
    
    cache.init_app(app)
    
    # Register blueprints
    app.register_blueprint(location_routes, url_prefix='/api/locations')
    app.register_blueprint(takeout_routes)
    app.register_blueprint(location_share_routes, url_prefix='/api/location')
    
    # --------------------------
    #AUTHENTIFICATION ROUTES
    # --------------------------
    @app.route('/signup', methods=['POST'])
    def signup():
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        
        try:
            user = create_user(email, password)
            return jsonify(user), 201
        except Exception as e:
            return jsonify({"error": str(e)}), 400

    # This login checks whether or not the user exists, password verification must be done in the frontend
    @app.route('/login', methods=['POST'])
    def login():
        data = request.get_json()
        email = data.get('email')
        
        try:
            user = get_user_by_email(email)
            return jsonify(user), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 404

    # --------------------------
    #PROFILE ROUTES
    # --------------------------
    @app.route('/profile', methods=['POST'])
    def save_profile():
        data = request.get_json()
        uid = data.get('uid')
        profile = data.get('profile')
        
        try:
            save_user_profile(uid, profile)
            return jsonify({"message": "Profile saved"}), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    @app.route('/profile/<uid>', methods=['GET'])
    def get_profile(uid):
        try:
            profile = get_user_profile(uid)
            if profile:
                return jsonify(profile), 200
            else:
                return jsonify({"error": "Profile not found"}), 404
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    # --------------------------
    #GOOGLE MAPS ROUTES
    # --------------------------  
    @app.route('/place-details', methods=['GET'])
    def place_details():
        place_id = request.args.get('place_id')
        if not place_id:
            return jsonify({"We need the place id"}), 400
        
        details = get_place_details(place_id)
        return jsonify(details), 200

    @app.route('/search-places', methods=['GET'])
    def search_places_route():
        query = request.args.get('query')
        location = request.args.get('location') 
        radius = request.args.get('radius', default=5000, type=int)
        
        if not query:
            return jsonify({"empty query"}), 400
        
        results = search_places(query, location, radius)
        return jsonify(results), 200

    @app.route('/health')
    def health_check():
        return {'status': 'healthy'}
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)