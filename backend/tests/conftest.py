import pytest
from unittest.mock import MagicMock
from backend.app import app as flask_app
from backend.services.cache import cache

@pytest.fixture
def app():
    flask_app.config.update({
        'TESTING': True,
        'CACHE_TYPE': 'simple'
    })
    cache.init_app(flask_app)
    return flask_app

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def mock_gmaps(monkeypatch):
    mock = MagicMock()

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

    mock.geocode.return_value = [{
        'geometry': {
            'location': {
                'lat': 40.7128,
                'lng': -74.0060
            }
        },
        'formatted_address': '123 Test St, Test City, TS 12345'
    }]

    monkeypatch.setattr('backend.services.google_maps.gmaps', mock)
    return mock

@pytest.fixture
def mock_credentials():
    return {
        'token': 'test_token',
        'refresh_token': 'test_refresh_token',
        'token_uri': 'https://oauth2.googleapis.com/token',
        'client_id': 'test_client_id',
        'client_secret': 'test_client_secret',
        'scopes': ['https://www.googleapis.com/auth/maps.browsed']
    }
