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
                'Takeout' in root or
                'Timeline' in root or
                'My Activity' in root
            ):
                file_path = os.path.join(root, file)
                print(f"Found relevant file: {file_path}")  # Debug print
                relevant_files.append(file_path)
    
    if not relevant_files:
        print(f"No relevant files found in {takeout_dir}")
        print("Available files:")
        for root, dirs, files in os.walk(takeout_dir):
            for file in files:
                print(f"- {os.path.join(root, file)}")
    
    return relevant_files

def parse_places_from_json(file_path: str) -> List[Dict[str, Any]]:
    """
    Parse a Google Maps Takeout JSON file for places, timestamps, and categories.
    Returns a list of normalized place dicts.
    """
    places = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        # Handle different JSON structures
        if isinstance(data, dict):
            # Saved Places, Labeled Places, etc.
            if 'features' in data:
                for feat in data['features']:
                    props = feat.get('properties', {})
                    if props.get('name'):  # Only add if there's a name
                        places.append({
                            'name': props.get('name'),
                            'address': props.get('address'),
                            'category': props.get('category'),
                            'visited': props.get('visited', True),
                            'timestamp': props.get('timestamp'),
                        })
            
            # Timeline/Location History
            elif 'timelineObjects' in data:
                for obj in data['timelineObjects']:
                    if 'placeVisit' in obj:
                        pv = obj['placeVisit']
                        loc = pv.get('location', {})
                        if loc.get('name'):  # Only add if there's a name
                            places.append({
                                'name': loc.get('name'),
                                'address': loc.get('address'),
                                'category': None,
                                'visited': True,
                                'timestamp': pv.get('duration', {}).get('startTimestampMs'),
                            })
            
            # Reviews
            elif 'reviews' in data:
                for review in data['reviews']:
                    if review.get('name'):  # Only add if there's a name
                        places.append({
                            'name': review.get('name'),
                            'address': review.get('address'),
                            'category': review.get('category'),
                            'visited': True,
                            'timestamp': review.get('date'),
                        })
            
            # Added dishes, products, activities
            elif 'contributions' in data:
                for contrib in data['contributions']:
                    if contrib.get('name'):  # Only add if there's a name
                        places.append({
                            'name': contrib.get('name'),
                            'address': contrib.get('address'),
                            'category': contrib.get('type'),
                            'visited': True,
                            'timestamp': contrib.get('date_added'),
                        })
        
        # FeatureCollection format
        elif isinstance(data, dict) and data.get('type') == 'FeatureCollection':
            for feat in data.get('features', []):
                props = feat.get('properties', {})
                if props.get('name'):  # Only add if there's a name
                    places.append({
                        'name': props.get('name'),
                        'address': props.get('address'),
                        'category': props.get('category'),
                        'visited': True,
                        'timestamp': props.get('date'),
                    })
                    
    except Exception as e:
        print(f"Error parsing {file_path}: {e}")
    
    return places

def normalize_places(places: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Normalize the places list for Gemini input: name, category, (optional) address, and visit count.
    """
    summary = {}
    for place in places:
        if not place.get('name'):  # Skip places without names
            continue
            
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
    # Very basic sentiment extraction from reviews
    import glob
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
        except Exception as e:
            print(f"Error processing review file {review_file}: {e}")
            continue
    
    return {'sentiment_summary': sentiment, 'sample_reviews': review_texts[:5]}

def extract_time_of_day_prefs(normalized):
    from datetime import datetime
    # Morning: 5-12, Afternoon: 12-17, Evening: 17-22, Night: 22-5
    tod_bins = {'morning': 0, 'afternoon': 0, 'evening': 0, 'night': 0}
    
    for place in normalized:
        for ts in place.get('timestamps', []):
            try:
                # Handle different timestamp formats
                if isinstance(ts, str):
                    if ts.endswith('Z'):
                        dt = datetime.fromisoformat(ts.replace('Z', ''))
                    else:
                        # Try parsing as milliseconds timestamp
                        dt = datetime.fromtimestamp(int(ts) / 1000)
                else:
                    continue
                    
                hour = dt.hour
                if 5 <= hour < 12:
                    tod_bins['morning'] += 1
                elif 12 <= hour < 17:
                    tod_bins['afternoon'] += 1
                elif 17 <= hour < 22:
                    tod_bins['evening'] += 1
                else:
                    tod_bins['night'] += 1
            except Exception as e:
                print(f"Error processing timestamp {ts}: {e}")
                continue
    
    # Find the most common time of day
    top_time = max(tod_bins.items(), key=lambda x: x[1])[0]
    
    return {
        'time_of_day_counts': tod_bins,
        'top_time_of_day': top_time
    }

def extract_city_trends(normalized):
    from collections import defaultdict
    city_data = defaultdict(lambda: {'visit_count': 0, 'places': defaultdict(int)})
    
    for place in normalized:
        if not place.get('address'):
            continue
            
        # Try to extract city from address
        address_parts = place['address'].split(',')
        if len(address_parts) >= 2:
            city = address_parts[-2].strip()
            city_data[city]['visit_count'] += place.get('visit_count', 1)
            city_data[city]['places'][place['name']] += place.get('visit_count', 1)
    
    # Convert to a Firestore-compatible format
    city_summary = {}
    for city, data in city_data.items():
        # Convert places to a list of strings instead of tuples
        top_places = [p[0] for p in sorted(data['places'].items(), key=lambda x: x[1], reverse=True)[:3]]
        city_summary[city] = {
            'visit_count': data['visit_count'],
            'top_places': top_places
        }
    
    # Get top 3 cities by visit count
    top_cities = sorted(city_data.keys(), key=lambda x: city_data[x]['visit_count'], reverse=True)[:3]
    
    return {
        'top_cities': top_cities,
        'city_summary': city_summary
    }

def main(takeout_dir: str) -> Dict[str, Any]:
    """
    Main function to process takeout data and generate a user profile.
    """
    try:
        # Find and parse all relevant JSON files
        json_files = find_relevant_json_files(takeout_dir)
        if not json_files:
            print(f"No relevant JSON files found in {takeout_dir}")
            return None
            
        all_places = []
        for file_path in json_files:
            places = parse_places_from_json(file_path)
            all_places.extend(places)
        
        if not all_places:
            print("No places found in the takeout data")
            return None
            
        # Normalize the places
        normalized = normalize_places(all_places)
        print(f"Normalized {len(normalized)} places. Output: normalized_places.json")
        
        # Save normalized places for debugging
        with open(os.path.join(takeout_dir, 'normalized_places.json'), 'w') as f:
            json.dump(normalized, f, indent=2)
        
        # Generate the user profile
        profile = {
            'favorites': extract_favorites(normalized),
            'sentiments': extract_sentiments(takeout_dir),
            'time_of_day_preferences': extract_time_of_day_prefs(normalized),
            'city_trends': extract_city_trends(normalized),
            'places': normalized
        }
        
        # Save the profile for debugging
        with open(os.path.join(takeout_dir, 'user_profile.json'), 'w') as f:
            json.dump(profile, f, indent=2)
        print("User profile output: user_profile.json")
        
        # Print a sample for debugging
        print("Sample for Gemini prompt:")
        print(json.dumps(profile, indent=2))
        
        return profile
        
    except Exception as e:
        print(f"Error processing takeout data: {e}")
        return None

if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        print("Usage: python takeout_parser.py <takeout_folder>")
    else:
        main(sys.argv[1])
