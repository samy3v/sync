from flask import Blueprint, request, jsonify
from backend.services.recommendation_service import get_recommendations
from backend.firebase.firestore import db

recommendation_bp = Blueprint('recommendation_bp', __name__)

@recommendation_bp.route('/recommend', methods=['POST'])
def recommend():
    data = request.get_json()
    if not data or 'city' not in data or 'path' not in data:
        return jsonify({'error': 'Missing city or user path'}), 400

    city = data['city']
    user_path = data['path']

    try:
        # Get user preferences from Firestore
        user_doc = db.collection("users").document(user_path).get()
        if not user_doc.exists:
            return jsonify({'error': 'User not found'}), 404

        user_data = user_doc.to_dict()
        preferences = user_data.get('preferences', {})
        visited = user_data.get('visited', [])

        # Get recommendations based on preferences and visited places
        recommendations = get_recommendations(city, preferences, visited)
        
        return jsonify({
            'recommendations': recommendations,
            'message': f'Found {len(recommendations)} recommendations for {city}'
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500 