import pytest
from backend.services.google_maps import (
    get_place_details,
    search_places,
    get_user_search_history,
    get_place_recommendations,
    calculate_distances,
    geocode_address
)
from backend.services.cache import cached_response

def test_get_place_details(mock_gmaps):
    """Test getting place details."""
    details = get_place_details('test_place_id')
    assert details['name'] == 'Test Place'
    assert details['formatted_address'] == '123 Test St'
    mock_gmaps.place.assert_called_once_with(place_id='test_place_id')

def test_search_places(mock_gmaps):
    """Test place search functionality."""
    results = search_places('restaurant', '40.7128,-74.0060', 5000)
    assert len(results) == 2
    assert results[0]['name'] == 'Test Place 1'
    mock_gmaps.places.assert_called_once_with(
        query='restaurant',
        location='40.7128,-74.0060',
        radius=5000
    )

def test_get_place_recommendations(mock_gmaps):
    """Test place recommendations."""
    preferences = {
        'restaurant': ['italian', 'japanese']
    }
    location = '40.7128,-74.0060'
    radius = 5000
    recommendations = get_place_recommendations(preferences, location, radius)
    assert len(recommendations) > 0
    mock_gmaps.places_nearby.assert_called_with(
        location=location,
        radius=radius,
        type='restaurant',
        keyword='italian OR japanese'
    )

def test_calculate_distances(mock_gmaps):
    """Test distance calculation."""
    origin = '40.7128,-74.0060'
    destinations = ['41.8781,-87.6298']
    distances = calculate_distances(origin, destinations)
    assert len(distances) > 0
    assert distances[0]['distance']['value'] == 8046
    mock_gmaps.distance_matrix.assert_called_once_with(
        origins=[origin],
        destinations=destinations,
        mode='driving',
        units='imperial'
    )

def test_geocode_address(mock_gmaps):
    """Test geocoding functionality."""
    address = '123 Test St'
    location = geocode_address(address)
    assert location['lat'] == 40.7128
    assert location['lng'] == -74.0060
    assert location['formatted_address'] == '123 Test St, Test City, TS 12345'
    mock_gmaps.geocode.assert_called_once_with(address)

def test_cache_decorator():
    """Test the caching decorator."""
    test_cache = {}
    
    @cached_response(timeout=300)
    def test_function(arg):
        return f"Result for {arg}"
    
    # First call should compute the result
    result1 = test_function("test")
    assert result1 == "Result for test"
    
    # Second call should use cached result
    result2 = test_function("test")
    assert result2 == result1
