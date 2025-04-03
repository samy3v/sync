from flask_caching import Cache
from functools import wraps
import json

# Initialize Flask-Caching with default config
# The actual config will be set when init_app is called
cache = Cache()

def cached_response(timeout=300):
    """
    Custom decorator for caching API responses
    Args:
        timeout: Cache timeout in seconds (default: 5 minutes)
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Create a cache key from the function name and arguments
            cache_key = f"{f.__name__}:{json.dumps(args)}:{json.dumps(kwargs)}"
            
            # Try to get the cached response
            response = cache.get(cache_key)
            if response is not None:
                return response
            
            # If no cache, call the function and cache the result
            response = f(*args, **kwargs)
            cache.set(cache_key, response, timeout=timeout)
            return response
        return decorated_function
    return decorator
