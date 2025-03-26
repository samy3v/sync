import pytest
from flask import url_for
import json

def test_health_check(client):
    """Test the health check endpoint."""
    response = client.get('/health')
    assert response.status_code == 200
    assert response.json == {'status': 'healthy'}

def test_search_places(client, mock_gmaps):
    """Test the place search endpoint."""
    response = client.get('/api/locations/places/search?query=restaurant')
    assert response.status_code == 401  # Should require auth
    
    # Test with mock auth
    headers = {'Authorization': 'Bearer test_token'}
    response = client.get('/api/locations/places/search?query=restaurant', headers=headers)
    assert response.status_code == 200
    data = response.json
    assert len(data['results']) == 2
    assert data['results'][0]['name'] == 'Test Place 1'

def test_get_place_details(client, mock_gmaps):
    """Test getting place details."""
    headers = {'Authorization': 'Bearer test_token'}
    response = client.get('/api/locations/places/test_place_id', headers=headers)
    assert response.status_code == 200
    data = response.json
    assert data['details']['name'] == 'Test Place'
    assert data['details']['rating'] == 4.5

def test_get_recommendations(client, mock_gmaps):
    """Test the recommendations endpoint."""
    headers = {'Authorization': 'Bearer test_token'}
    data = {
        'preferences': {'restaurant': ['italian', 'japanese']},
        'location': '40.7128,-74.0060',
        'radius': 5000
    }
    response = client.post('/api/locations/recommendations', 
                         headers=headers,
                         json=data)
    assert response.status_code == 200
    assert 'recommendations' in response.json
    assert len(response.json['recommendations']) > 0

def test_calculate_distances(client, mock_gmaps):
    """Test the distance calculation endpoint."""
    headers = {'Authorization': 'Bearer test_token'}
    data = {
        'origin': '40.7128,-74.0060',
        'destinations': ['41.8781,-87.6298']
    }
    response = client.post('/api/locations/distances',
                          headers=headers,
                          json=data)
    assert response.status_code == 200
    distances = response.json['distances']
    assert len(distances) > 0
    assert 'distance' in distances[0]

def test_geocode(client, mock_gmaps):
    """Test the geocoding endpoint."""
    headers = {'Authorization': 'Bearer test_token'}
    response = client.get('/api/locations/geocode?address=123 Test St',
                         headers=headers)
    assert response.status_code == 200
    location = response.json['location']
    assert 'lat' in location
    assert 'lng' in location
    assert 'formatted_address' in location
