import os
import json
import shutil

def setup_test_environment():
    """Set up the test environment with mock files and environment variables."""
    
    # Create mock service account key if it doesn't exist
    service_account_path = os.path.join(os.path.dirname(__file__), '..', 'serviceAccountKey.json')
    mock_service_account_path = os.path.join(os.path.dirname(__file__), 'mock_serviceAccountKey.json')
    
    if not os.path.exists(service_account_path):
        shutil.copy2(mock_service_account_path, service_account_path)
    
    # Set up test environment variables
    os.environ.update({
        'GOOGLE_MAPS_API_KEY': 'test_api_key',
        'GOOGLE_CLIENT_ID': 'test_client_id',
        'GOOGLE_CLIENT_SECRET': 'test_client_secret',
        'OAUTH_REDIRECT_URI': 'http://localhost:3000/auth/callback',
        'JWT_SECRET_KEY': 'test_jwt_secret',
        'FRONTEND_URL': 'http://localhost:3000',
        'REDIS_URL': 'redis://localhost:6379/0'
    })

if __name__ == '__main__':
    setup_test_environment()
