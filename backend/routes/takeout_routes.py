import os
import tempfile
import zipfile
from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
from scripts import takeout_parser

# Blueprint for takeout upload & parsing endpoints

takeout_routes = Blueprint('takeout_routes', __name__)

UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER', tempfile.gettempdir())
ALLOWED_EXTENSIONS = {'zip'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@takeout_routes.route('/api/takeout/upload', methods=['POST'])
def upload_takeout():
    print("[DEBUG] /api/takeout/upload endpoint hit")
    if 'file' not in request.files:
        print("[DEBUG] No file part in request")
        return jsonify({'error': 'No file part'}), 400
    file = request.files['file']
    print(f"[DEBUG] Received file: {file.filename}")
    if file.filename == '':
        print("[DEBUG] No selected file")
        return jsonify({'error': 'No selected file'}), 400
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        save_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(save_path)
        print(f"[DEBUG] Saved file to: {save_path} (size: {os.path.getsize(save_path)} bytes)")
        # Extract zip
        extract_dir = os.path.join(UPLOAD_FOLDER, filename + '_extracted')
        os.makedirs(extract_dir, exist_ok=True)
        with zipfile.ZipFile(save_path, 'r') as zip_ref:
            zip_ref.extractall(extract_dir)
        print(f"[DEBUG] Extracted zip to: {extract_dir}")
        # Call parser
        user_profile = parse_takeout_folder(extract_dir)
        print("[DEBUG] Parsed user profile successfully")
        return jsonify({'user_profile': user_profile}), 200
    else:
        print("[DEBUG] Invalid file type")
        return jsonify({'error': 'Invalid file type'}), 400

def parse_takeout_folder(folder_path):
    files = takeout_parser.find_relevant_json_files(folder_path)
    all_places = []
    for file in files:
        all_places.extend(takeout_parser.parse_places_from_json(file))
    normalized = takeout_parser.normalize_places(all_places)
    favorites = takeout_parser.extract_favorites(normalized)
    sentiments = takeout_parser.extract_sentiments(folder_path)
    time_of_day_prefs = takeout_parser.extract_time_of_day_prefs(normalized)
    city_trends = takeout_parser.extract_city_trends(normalized)
    user_profile = {
        'favorites': favorites,
        'sentiments': sentiments,
        'time_of_day_preferences': time_of_day_prefs,
        'city_trends': city_trends,
        'places': normalized
    }
    return user_profile
