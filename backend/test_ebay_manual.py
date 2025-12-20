import os
import requests
import base64
from dotenv import load_dotenv

load_dotenv()

EBAY_CLIENT_ID = os.getenv("EBAY_CLIENT_ID")
EBAY_CLIENT_SECRET = os.getenv("EBAY_CLIENT_SECRET")

# Use Sandbox for testing since keys typically indicate it (SBX)
# If fails, we might try Production
BASE_URL = "https://api.sandbox.ebay.com" 
# BASE_URL = "https://api.ebay.com"

def get_access_token():
    print("1. Getting Access Token...")
    url = f"{BASE_URL}/identity/v1/oauth2/token"
    
    # Base64 encode credentials
    creds = f"{EBAY_CLIENT_ID}:{EBAY_CLIENT_SECRET}"
    b64_creds = base64.b64encode(creds.encode()).decode()
    
    headers = {
        "Authorization": f"Basic {b64_creds}",
        "Content-Type": "application/x-www-form-urlencoded"
    }
    
    data = {
        "grant_type": "client_credentials",
        "scope": "https://api.ebay.com/oauth/api_scope"
    }
    
    try:
        response = requests.post(url, headers=headers, data=data)
        if response.status_code == 200:
            token = response.json().get("access_token")
            print("   Success! Token received.")
            return token
        else:
            print(f"   Failed to get token: {response.status_code}")
            print(f"   Response: {response.text}")
            return None
    except Exception as e:
        print(f"   Error: {e}")
        return None

def search_ebay(token, query):
    print(f"\n2. Searching eBay for '{query}'...")
    url = f"{BASE_URL}/buy/browse/v1/item_summary/search"
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "X-EBAY-C-MARKETPLACE-ID": "EBAY_US"
    }
    
    params = {
        "q": query,
        "limit": 3
    }
    
    try:
        response = requests.get(url, headers=headers, params=params)
        if response.status_code == 200:
            data = response.json()
            items = data.get("itemSummaries", [])
            print(f"   Found {len(items)} items:")
            for item in items:
                title = item.get("title")
                price = item.get("price", {}).get("value")
                print(f"   - {title} (${price})")
        else:
            print(f"   Failed to search: {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"   Error: {e}")

if __name__ == "__main__":
    if not EBAY_CLIENT_ID or not EBAY_CLIENT_SECRET:
        print("Error: EBAY_CLIENT_ID or EBAY_CLIENT_SECRET not found in .env")
    else:
        token = get_access_token()
        if token:
            search_ebay(token, "party decorations")
