import pytest
from unittest.mock import patch, MagicMock
from backend.services.ai_service import (
    analyze_user_preferences,
    generate_location_recommendations,
    get_place_description,
)

@pytest.fixture
def mock_search_history():
    return [
        {
            "place_id": "123",
            "name": "Espresso Royale",
            "types": ["cafe", "food"],
            "timestamp": "2024-03-25T14:30:00Z"
        },
        {
            "place_id": "456",
            "name": "Sakanaya",
            "types": ["restaurant", "japanese"],
            "timestamp": "2024-03-24T19:00:00Z"
        }
    ]

@pytest.fixture
def mock_favorite_places():
    return [
        {
            "place_id": "789",
            "name": "Cafe Benne",
            "types": ["cafe", "food"],
            "rating": 4.5,
            "price_level": 2
        }
    ]

@pytest.fixture
def mock_preferences():
    return {
        "preferred_place_types": ["cafe", "restaurant"],
        "price_range": "$$",
        "preferred_cuisines": ["japanese", "coffee"],
        "ambiance_preferences": ["cozy", "quiet"],
        "typical_visit_times": ["afternoon", "evening"],
        "location_preferences": ["campus area"],
        "rating_threshold": 4.0
    }

def test_analyze_user_preferences(mock_search_history, mock_favorite_places):
    with patch('backend.services.ai_service.model') as mock_model:
        mock_response = MagicMock()
        mock_response.text = """{
            "preferred_place_types": ["cafe", "restaurant"],
            "price_range": "$$",
            "preferred_cuisines": ["japanese", "coffee"],
            "ambiance_preferences": ["cozy", "quiet"],
            "typical_visit_times": ["afternoon", "evening"],
            "location_preferences": ["campus area"],
            "rating_threshold": 4.0
        }"""
        mock_model.generate_content.return_value = mock_response

        result = analyze_user_preferences(mock_search_history, mock_favorite_places)

        assert isinstance(result, dict)
        assert "preferred_place_types" in result
        assert "price_range" in result
        assert len(result["preferred_cuisines"]) > 0

def test_generate_location_recommendations(mock_preferences):
    with patch('backend.services.ai_service.model') as mock_model:
        mock_response = MagicMock()
        mock_response.text = """{
            "recommended_searches": ["best cafes in seattle", "japanese restaurants downtown"],
            "place_types": ["cafe", "restaurant", "park"],
            "areas_to_explore": ["Capitol Hill", "Downtown"],
            "local_adaptations": ["Try local coffee roasters", "Visit Pike Place Market"]
        }"""
        mock_model.generate_content.return_value = mock_response

        result = generate_location_recommendations(mock_preferences, "Seattle")

        assert isinstance(result, dict)
        assert "recommended_searches" in result
        assert "areas_to_explore" in result
        assert len(result["recommended_searches"]) > 0

def test_get_place_description():
    with patch('backend.services.ai_service.model') as mock_model:
        mock_response = MagicMock()
        mock_response.text = "A cozy cafe perfect for studying with excellent coffee and quiet atmosphere."
        mock_model.generate_content.return_value = mock_response

        place_details = {
            "name": "Cafe Benne",
            "rating": 4.5,
            "types": ["cafe", "food"]
        }

        result = get_place_description(place_details)
        assert isinstance(result, str)
        assert len(result) > 0

def test_error_handling():
    with patch('backend.services.ai_service.model') as mock_model:
        mock_model.generate_content.side_effect = Exception("API Error")

        result = analyze_user_preferences([], [])
        assert isinstance(result, dict)
        assert result["preferred_place_types"] == []
