# Simple authentication helper for demo/development
# In production, replace with proper JWT or OAuth2 authentication

def get_current_user():
    """
    Mock authentication - returns a demo user
    In production, this would decode JWT token and return actual user
    """
    return {"id": 1, "username": "demo_user"}
