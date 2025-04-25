import os
import json
from typing import List, Dict, Any

def find_relevant_json_files(takeout_dir: str) -> List[str]:
    """
    Recursively find relevant Google Maps/Location History JSON files in a Takeout folder.
    Returns a list of file paths.
    """
    relevant_files = []
    for root, dirs, files in os.walk(takeout_dir):
        for file in files:
            # Add more patterns as needed for your data
            if file.endswith('.json') and (
                'Saved Places' in file or
                'Labeled Places' in file or
                'Visited Places' in file or
                'Location History' in file or
                'Maps' in root or
                'Takeout' in root
            ):
                relevant_files.append(os.path.join(root, file))
    return relevant_files

def parse_places_from_json(file_path: str) -> List[Dict[str, Any]]:
    """
    Parse a Google Maps Takeout JSON file for places, timestamps, and categories.
    Returns a list of normalized place dicts.
    Handles: Saved Places, Timeline/Location History, Reviews, Added dishes/products/activities, etc.
    """
    places = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        # Saved Places, Labeled Places, etc.
        if 'features' in data:
            for feat in data['features']:
                props = feat.get('properties', {})
                places.append({
                    'name': props.get('name'),
                    'address': props.get('address'),
                    'category': props.get('category'),
                    'visited': props.get('visited'),
                    'timestamp': props.get('timestamp'),
                })
        # Timeline/Location History (Timeline/ex_location_history.json)
        elif isinstance(data, dict) and 'timelineObjects' in data:
            for obj in data['timelineObjects']:
                if 'placeVisit' in obj:
                    pv = obj['placeVisit']
                    loc = pv.get('location', {})
                    places.append({
                        'name': loc.get('name'),
                        'address': loc.get('address'),
                        'category': None,
                        'visited': True,
                        'timestamp': pv.get('duration', {}).get('startTimestampMs'),
                    })
        # Reviews
        elif data.get('type') == 'FeatureCollection' and isinstance(data.get('features'), list):
            for feat in data['features']:
                props = feat.get('properties', {})
                loc = props.get('location', {})
                places.append({
                    'name': loc.get('name'),
                    'address': loc.get('address'),
                    'category': None,
                    'visited': True,
                    'timestamp': props.get('date'),
                })
        # Added dishes, products, activities
        elif 'contributions' in data:
            for contrib in data['contributions']:
                places.append({
                    'name': contrib.get('name'),
                    'address': contrib.get('address'),
                    'category': contrib.get('type'),
                    'visited': True,
                    'timestamp': contrib.get('date_added'),
                })
        # Electric vehicle settings (charging locations)
        elif 'electric_vehicle_profiles' in data:
            for profile in data['electric_vehicle_profiles']:
                for charger in profile.get('charging_locations', []):
                    places.append({
                        'name': charger.get('name'),
                        'address': charger.get('address'),
                        'category': 'EV Charging',
                        'visited': True,
                        'timestamp': charger.get('last_used'),
                    })
        # Questions and Answers (places from Q/A)
        elif all(k in data for k in ['questions', 'answers', 'replies', 'thumbs_ups']):
            for q in data['questions']:
                places.append({
                    'name': q.get('place'),
                    'address': None,
                    'category': 'Question',
                    'visited': True,
                    'timestamp': q.get('date_asked'),
                })
            for a in data['answers']:
                places.append({
                    'name': a.get('place'),
                    'address': None,
                    'category': 'Answer',
                    'visited': True,
                    'timestamp': a.get('date_answered'),
                })
        # Add more structures as needed
    except Exception as e:
        print(f"Error parsing {file_path}: {e}")
    return places

def normalize_places(places: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Normalize the places list for Gemini input: name, category, (optional) address, and visit count.
    """
    summary = {}
    for place in places:
        key = (place.get('name'), place.get('category'))
        if key not in summary:
            summary[key] = {
                'name': place.get('name'),
                'category': place.get('category'),
                'address': place.get('address'),
                'visit_count': 0,
                'timestamps': []
            }
        summary[key]['visit_count'] += 1
        if place.get('timestamp'):
            summary[key]['timestamps'].append(place['timestamp'])
    return list(summary.values())

def extract_favorites(normalized):
    # Top categories (activities)
    category_counts = {}
    place_counts = {}
    for place in normalized:
        cat = place.get('category')
        name = place.get('name')
        if cat:
            category_counts[cat] = category_counts.get(cat, 0) + place.get('visit_count', 0)
        if name:
            place_counts[name] = place_counts.get(name, 0) + place.get('visit_count', 0)
    favorite_activities = sorted(category_counts.items(), key=lambda x: x[1], reverse=True)[:3]
    favorite_places = sorted(place_counts.items(), key=lambda x: x[1], reverse=True)[:3]
    return {
        'favorite_activities': [a[0] for a in favorite_activities],
        'favorite_places': [p[0] for p in favorite_places]
    }

def extract_sentiments(takeout_dir: str):
    # Very basic sentiment extraction from reviews (positive/negative/neutral count)
    import glob
    import re
    pos_words = ['amazing', 'great', 'good', 'friendly', 'recommend', 'beautiful', 'delicious', 'best', 'happy', 'worth']
    neg_words = ['bad', 'slow', 'wrong', 'not', 'crowded', 'worst', 'unhappy', 'problem']
    sentiment = {'positive': 0, 'negative': 0, 'neutral': 0}
    review_texts = []
    for review_file in glob.glob(os.path.join(takeout_dir, '**', 'Reviews.json'), recursive=True):
        try:
            with open(review_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            for feat in data.get('features', []):
                props = feat.get('properties', {})
                text = props.get('review_text', '')
                if text:
                    review_texts.append(text)
                    text_lower = text.lower()
                    pos = sum(w in text_lower for w in pos_words)
                    neg = sum(w in text_lower for w in neg_words)
                    if pos > neg:
                        sentiment['positive'] += 1
                    elif neg > pos:
                        sentiment['negative'] += 1
                    else:
                        sentiment['neutral'] += 1
        except Exception:
            continue
    return {'sentiment_summary': sentiment, 'sample_reviews': review_texts[:5]}

from collections import defaultdict, Counter
from datetime import datetime
import re

def extract_time_of_day_prefs(normalized):
    # Morning: 5-12, Afternoon: 12-17, Evening: 17-22, Night: 22-5
    tod_bins = {'morning': 0, 'afternoon': 0, 'evening': 0, 'night': 0}
    for place in normalized:
        for ts in place.get('timestamps', []):
            try:
                dt = datetime.fromisoformat(ts.replace('Z', ''))
                hour = dt.hour
                if 5 <= hour < 12:
                    tod_bins['morning'] += 1
                elif 12 <= hour < 17:
                    tod_bins['afternoon'] += 1
                elif 17 <= hour < 22:
                    tod_bins['evening'] += 1
                else:
                    tod_bins['night'] += 1
            except Exception:
                continue
    top_pref = max(tod_bins, key=tod_bins.get) if tod_bins else None
    return {'time_of_day_counts': tod_bins, 'top_time_of_day': top_pref}

def extract_city_trends(normalized):
    city_pattern = re.compile(r',\s*([^,]+),\s*[A-Z]{2,}', re.IGNORECASE)
    city_counts = Counter()
    city_places = defaultdict(list)
    for place in normalized:
        addr = place.get('address', '')
        if not isinstance(addr, str) or not addr:
            continue  # skip if address is None or not a string
        match = city_pattern.search(addr)
        if match:
            city = match.group(1).strip()
            city_counts[city] += place.get('visit_count', 0)
            city_places[city].append(place['name'])
    top_cities = city_counts.most_common(3)
    city_summary = {city: {'visit_count': count, 'top_places': Counter(city_places[city]).most_common(3)} for city, count in top_cities}
    return {'top_cities': [c[0] for c in top_cities], 'city_summary': city_summary}

def main(takeout_dir: str):
    files = find_relevant_json_files(takeout_dir)
    all_places = []
    for file in files:
        all_places.extend(parse_places_from_json(file))
    normalized = normalize_places(all_places)
    with open('normalized_places.json', 'w', encoding='utf-8') as f:
        json.dump(normalized, f, indent=2)
    favorites = extract_favorites(normalized)
    sentiments = extract_sentiments(takeout_dir)
    time_of_day_prefs = extract_time_of_day_prefs(normalized)
    city_trends = extract_city_trends(normalized)
    user_profile = {
        'favorites': favorites,
        'sentiments': sentiments,
        'time_of_day_preferences': time_of_day_prefs,
        'city_trends': city_trends,
        'places': normalized
    }
    with open('user_profile.json', 'w', encoding='utf-8') as f:
        json.dump(user_profile, f, indent=2)
    print(f"Normalized {len(normalized)} places. Output: normalized_places.json")
    print(f"User profile output: user_profile.json")
    print("Sample for Gemini prompt:")
    print(user_profile)

if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        print("Usage: python takeout_parser.py <takeout_folder>")
    else:
        main(sys.argv[1])
