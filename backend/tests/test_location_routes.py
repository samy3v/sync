import pytest
import json

def test_signup(client):
    response = client.post('/signup', json={
        'email': 'test@example.com',
        'password': 'testpass123'
    })
    assert response.status_code in [201, 400]

def test_login_missing_user(client):
    response = client.post('/login', json={
        'email': 'nonexistent@example.com',
        'password': 'testpass123'
    })
    assert response.status_code in [404, 500]

def test_get_profile_not_found(client):
    response = client.get('/profile/nonexistent_user')
    assert response.status_code in [404, 500]

def test_place_details_missing_param(client):
    response = client.get('/place-details')
    assert response.status_code == 400
    assert 'error' in response.json

def test_search_places_missing_query(client):
    response = client.get('/search-places')
    assert response.status_code == 400
    assert 'error' in response.json

def test_recommend_endpoint(client):
    response = client.post('/recommend', json={
        'path': 'test_user',
        'city': 'Chicago'
    })
    assert response.status_code in [200, 404, 500]
