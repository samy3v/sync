import pytest
from app import create_app
import os
import json
from unittest.mock import MagicMock

@pytest.fixture
def app():
    """Create and configure a test Flask application instance."""
    app = create_app(testing=True)
    app.config.update({
        'TESTING': True,
        'CACHE_TYPE': 'simple'  # Use simple cache for testing
    })
    return app

@pytest.fixture
def client(app):
    """Create a test client for the app."""
    return app.test_client()

@pytest.fixture
def mock_gmaps(monkeypatch):
    """Mock the Google Maps client."""
    mock = MagicMock()
    
    # Mock place details response
    mock.place.return_value = {
        'result': {
            'place_id': 'test_place_id',
            'name': 'Test Place',
            'formatted_address': '123 Test St',
            'rating': 4.5,
            'types': ['restaurant', 'food'],
            'price_level': 2,
            'user_ratings_total': 100
        }
    }
    
    # Mock place search response
    mock.places.return_value = {
        'results': [
            {
                'place_id': 'test_place_1',
                'name': 'Test Place 1',
                'rating': 4.5,
                'types': ['restaurant', 'italian'],
                'price_level': 2
            },
            {
                'place_id': 'test_place_2',
                'name': 'Test Place 2',
                'rating': 4.0,
                'types': ['restaurant', 'japanese'],
                'price_level': 3
            }
        ]
    }
    
    # Mock places nearby response
    mock.places_nearby.return_value = {
        'results': [
            {
                'place_id': 'nearby_1',
                'name': 'Nearby Place 1',
                'rating': 4.8,
                'types': ['restaurant', 'cafe'],
                'price_level': 2
            }
        ],
        'next_page_token': None
    }
    
    # Mock distance matrix response
    mock.distance_matrix.return_value = {
        'rows': [{
            'elements': [
                {
                    'status': 'OK',
                    'distance': {'text': '5 mi', 'value': 8046},
                    'duration': {'text': '15 mins', 'value': 900}
                }
            ]
        }]
    }
    
    # Mock geocode response
    mock.geocode.return_value = [{
        'geometry': {
            'location': {
                'lat': 40.7128,
                'lng': -74.0060
            }
        },
        'formatted_address': '123 Test St, Test City, TS 12345'
    }]
    
    # Set up mock for search history
    mock.search_history = MagicMock(return_value={
        'places': [
            {
                'place_id': 'history_1',
                'name': 'Historical Place 1',
                'types': ['restaurant', 'bar']
            }
        ]
    })
    
    monkeypatch.setattr('services.google_maps.gmaps', mock)
    return mock

@pytest.fixture
def mock_credentials():
    """Mock Google OAuth credentials."""
    return {
        'token': 'test_token',
        'refresh_token': 'test_refresh_token',
        'token_uri': 'https://oauth2.googleapis.com/token',
        'client_id': 'test_client_id',
        'client_secret': 'test_client_secret',
        'scopes': ['https://www.googleapis.com/auth/maps.browsed']
    }
