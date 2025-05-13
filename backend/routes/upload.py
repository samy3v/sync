from flask import Blueprint, request, jsonify
import os
import zipfile
from backend.scripts.takeout_parser import main as parse_takeout
from backend.firebase.firestore import save_user_profile
import json

upload_bp = Blueprint('upload', __name__)

@upload_bp.route('/upload_takeout', methods=['POST'])
def upload_takeout():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    # Create a directory for the user if it doesn't exist
    user_id = request.form.get('userId', 'test_user')
    takeout_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), user_id)
    os.makedirs(takeout_dir, exist_ok=True)

    # Save the uploaded file
    file_path = os.path.join(takeout_dir, file.filename)
    file.save(file_path)

    try:
        # If it's a zip file, extract it
        if file.filename.endswith('.zip'):
            print(f"Extracting zip file: {file_path}")
            with zipfile.ZipFile(file_path, 'r') as zip_ref:
                zip_ref.extractall(takeout_dir)
            print(f"Extracted to: {takeout_dir}")
            
            # Remove the zip file after extraction
            os.remove(file_path)
            
            # Find the extracted directory
            extracted_dirs = [d for d in os.listdir(takeout_dir) 
                            if os.path.isdir(os.path.join(takeout_dir, d)) 
                            and 'takeout' in d.lower()]
            
            if extracted_dirs:
                takeout_dir = os.path.join(takeout_dir, extracted_dirs[0])
                print(f"Using extracted directory: {takeout_dir}")

        # Parse the takeout data
        user_profile = parse_takeout(takeout_dir)
        
        if not user_profile:
            return jsonify({'error': 'Failed to parse takeout data'}), 400

        # Save the processed profile to Firestore
        save_user_profile(user_id, user_profile)
        
        # Also save the profile locally for debugging
        profile_path = os.path.join(takeout_dir, 'user_profile.json')
        with open(profile_path, 'w') as f:
            json.dump(user_profile, f, indent=2)
        
        return jsonify({
            'message': 'Takeout data uploaded and processed successfully',
            'profile': user_profile
        }), 200
    except Exception as e:
        print(f"Error processing takeout: {e}")
        return jsonify({'error': str(e)}), 500
