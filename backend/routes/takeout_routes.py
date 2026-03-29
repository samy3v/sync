import os
import tempfile
import zipfile
from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
from backend.scripts import takeout_parser

takeout_routes = Blueprint('takeout_routes', __name__)

UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER', tempfile.gettempdir())
ALLOWED_EXTENSIONS = {'zip'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@takeout_routes.route('/api/takeout/upload', methods=['POST'])
def upload_takeout():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    if not (file and allowed_file(file.filename)):
        return jsonify({'error': 'Invalid file type'}), 400

    filename = secure_filename(file.filename)
    save_path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(save_path)

    extract_dir = os.path.join(UPLOAD_FOLDER, filename + '_extracted')
    os.makedirs(extract_dir, exist_ok=True)
    with zipfile.ZipFile(save_path, 'r') as zip_ref:
        zip_ref.extractall(extract_dir)

    user_profile = parse_takeout_folder(extract_dir)
    return jsonify({'user_profile': user_profile}), 200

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
    return {
        'favorites': favorites,
        'sentiments': sentiments,
        'time_of_day_preferences': time_of_day_prefs,
        'city_trends': city_trends,
        'places': normalized
    }
