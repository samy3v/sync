# IMPORT THE NECESSARY LIBRARIES
from flask import Flask, request, jsonify

#ALLOWS FRONTEND/BACKEND COMMUNICATION
from flask_cors import CORS 

#FIREBASE FOR AUTHENTIFICATION
import firebase_admin  
from firebase_admin import credentials
from backend.firebase.auth import create_user, get_user_by_email
from backend.firebase.firestore import save_user_profile, get_user_profile
import requests

#GOOGLE MAPS 
from backend.services.google_maps import get_place_details, search_places

import os 
# LOADING VARIABLES FROM THE .ENV FILE 
from dotenv import load_dotenv 
from backend.services.cache import cache
from backend.routes.upload import upload_bp

from backend.scripts.analyze_n_rec import analyze_and_recommend

load_dotenv()

app = Flask(__name__)
app.register_blueprint(upload_bp)
cache.init_app(app)
CORS(app)

# --------------------------
#AUTHENTIFICATION ROUTES
# --------------------------
@app.route('/signup', methods=['POST'])
def signup():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    
    try:
        print(email)
        user = create_user(email, password)
        print("User Created")
        return jsonify(user), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    user = get_user_by_email(email)
    if "error" in user:
        return jsonify({"error": "User not found"}), 404
    try:
        FIREBASE_KEY = os.getenv('FIREBASE_WEB_API_KEY')
        response = requests.post(
            f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={FIREBASE_KEY}",
            json={"email": email, "password": password, "returnSecureToken": True}
        ).json()
        if 'error' in response:
            return jsonify({"error": response['error']['message']}), 401

        return jsonify({
            "uid": user["uid"],
            "email": email,
            "token": response['idToken']  
        }), 200
    except Exception as e:
        return jsonify({"error": "Login failed"}), 500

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

@app.route("/recommend", methods=["POST"])
def recommend():
    data = request.get_json()
    takeout_path = data["path"]
    city = data["city"]

    results = analyze_and_recommend(takeout_path, city)
    return jsonify(results)

if __name__ == '__main__':
    app.run() 