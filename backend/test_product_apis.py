#!/usr/bin/env python3
"""
Unified API Test Script for Product APIs
Tests: SerpAPI, RapidAPI (Walmart), RapidAPI (Amazon), eBay
Usage: python backend/test_product_apis.py [api_name]
       api_name: serpapi, walmart, amazon, ebay, all (default)
"""
import os
import sys
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# API Keys
SERP_API_KEY = os.getenv("SERP_API_KEY")
RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY")  # Single key for all RapidAPI services
WALMART_API_HOST = os.getenv("WALMART_API_HOST", "walmart28.p.rapidapi.com")
AMAZON_API_HOST = os.getenv("AMAZON_API_HOST", "real-time-amazon-data.p.rapidapi.com")
EBAY_CLIENT_ID = os.getenv("EBAY_CLIENT_ID")
EBAY_CLIENT_SECRET = os.getenv("EBAY_CLIENT_SECRET")


def test_serpapi():
    """Test SerpAPI (Google Shopping)"""
    print("\n" + "="*60)
    print("🔍 Testing SerpAPI (Google Shopping)")
    print("="*60)
    
    if not SERP_API_KEY:
        print("❌ ERROR: SERP_API_KEY not found in .env file")
        return False
    
    print(f"🔑 API Key: {SERP_API_KEY[:20]}...")
    
    url = "https://serpapi.com/search.json"
    params = {
        "engine": "google_shopping",
        "q": "party decorations",
        "api_key": SERP_API_KEY,
        "num": 3
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        print(f"📡 Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            
            if "shopping_results" in data:
                print(f"✅ SUCCESS! Found {len(data['shopping_results'])} products\n")
                
                for i, product in enumerate(data['shopping_results'][:3], 1):
                    print(f"{i}. {product.get('title', 'N/A')[:50]}")
                    print(f"   💰 {product.get('price', 'N/A')} | 🏪 {product.get('source', 'N/A')}")
                
                return True
            else:
                print(f"⚠️  No results. Response keys: {list(data.keys())}")
                return False
        else:
            print(f"❌ ERROR: Status {response.status_code}")
            print(f"Response: {response.text[:200]}")
            return False
            
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False


def test_walmart_api():
    """Test RapidAPI - Walmart"""
    print("\n" + "="*60)
    print("🛒 Testing RapidAPI - Walmart")
    print("="*60)
    
    if not RAPIDAPI_KEY:
        print("❌ ERROR: RAPIDAPI_KEY not found in .env file")
        return False
    
    print(f"🔑 API Key: {RAPIDAPI_KEY[:20]}...")
    print(f"🌐 Host: {WALMART_API_HOST}")
    
    # Using walmart28 API endpoint for product search
    url = f"https://{WALMART_API_HOST}/v1/search"
    headers = {
        "X-RapidAPI-Key": RAPIDAPI_KEY,
        "X-RapidAPI-Host": WALMART_API_HOST
    }
    params = {
        "query": "party supplies",
        "page": "1",
        "limit": "10"
    }
    
    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
        print(f"📡 Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            
            # Check for products in response
            if "data" in data and "items" in data["data"]:
                items = data["data"]["items"]
                print(f"✅ SUCCESS! Found {len(items)} products\n")
                
                for i, item in enumerate(items[:3], 1):
                    title = item.get('title', item.get('name', 'N/A'))
                    price_info = item.get('price', {})
                    
                    if isinstance(price_info, dict):
                        price = price_info.get('current', price_info.get('amount', 'N/A'))
                    else:
                        price = price_info
                    
                    print(f"{i}. {title[:50]}")
                    print(f"   💰 ${price} | 🏪 Walmart")
                
                return True
            elif "items" in data:
                # Alternative response structure
                items = data["items"]
                print(f"✅ SUCCESS! Found {len(items)} products\n")
                
                for i, item in enumerate(items[:3], 1):
                    print(f"{i}. {item.get('title', item.get('name', 'N/A'))[:50]}")
                    print(f"   💰 {item.get('price', 'N/A')} | 🏪 Walmart")
                
                return True
            else:
                print(f"⚠️  No results. Response keys: {list(data.keys())}")
                print(f"Sample response: {str(data)[:200]}")
                return False
        elif response.status_code == 401:
            print("❌ ERROR: Invalid API key (401)")
            return False
        elif response.status_code == 403:
            print("❌ ERROR: Access forbidden (403) - Check subscription")
            print("Make sure you've subscribed to the Walmart API on RapidAPI")
            return False
        elif response.status_code == 429:
            print("❌ ERROR: Rate limit exceeded (429)")
            return False
        else:
            print(f"❌ ERROR: Status {response.status_code}")
            print(f"Response: {response.text[:200]}")
            return False
            
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False


def test_amazon_api():
    """Test RapidAPI - Real-Time Amazon Data"""
    print("\n" + "="*60)
    print("📦 Testing RapidAPI - Amazon")
    print("="*60)
    
    if not RAPIDAPI_KEY:
        print("❌ ERROR: RAPIDAPI_KEY not found in .env file")
        return False
    
    print(f"🔑 API Key: {RAPIDAPI_KEY[:20]}...")
    print(f"🌐 Host: {AMAZON_API_HOST}")
    
    url = f"https://{AMAZON_API_HOST}/search"
    headers = {
        "X-RapidAPI-Key": RAPIDAPI_KEY,
        "X-RapidAPI-Host": AMAZON_API_HOST
    }
    params = {"query": "party balloons", "page": "1", "country": "US"}
    
    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
        print(f"📡 Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            
            if "data" in data and "products" in data["data"]:
                products = data["data"]["products"]
                print(f"✅ SUCCESS! Found {len(products)} products\n")
                
                for i, product in enumerate(products[:3], 1):
                    print(f"{i}. {product.get('product_title', 'N/A')[:50]}")
                    print(f"   💰 {product.get('product_price', 'N/A')} | ⭐ {product.get('product_star_rating', 'N/A')}")
                
                return True
            else:
                print(f"⚠️  No results. Response keys: {list(data.keys())}")
                return False
        elif response.status_code == 401:
            print("❌ ERROR: Invalid API key (401)")
            return False
        elif response.status_code == 403:
            print("❌ ERROR: Access forbidden (403) - Check subscription")
            return False
        elif response.status_code == 429:
            print("❌ ERROR: Rate limit exceeded (429)")
            return False
        else:
            print(f"❌ ERROR: Status {response.status_code}")
            print(f"Response: {response.text[:200]}")
            return False
            
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False


def test_ebay_api():
    """Test eBay Browse API"""
    print("\n" + "="*60)
    print("🏷️  Testing eBay Browse API")
    print("="*60)
    
    if not EBAY_CLIENT_ID or not EBAY_CLIENT_SECRET:
        print("⚠️  EBAY_CLIENT_ID or EBAY_CLIENT_SECRET not found in .env")
        print("ℹ️  Skipping eBay test (optional)")
        return None  # None means skipped, not failed
    
    print(f"🔑 Client ID: {EBAY_CLIENT_ID[:20]}...")
    print("ℹ️  eBay API test not yet implemented (requires OAuth flow)")
    return None


def print_summary(results):
    """Print test summary"""
    print("\n" + "="*60)
    print("📊 TEST SUMMARY")
    print("="*60)
    
    total = len([r for r in results.values() if r is not None])
    passed = len([r for r in results.values() if r is True])
    failed = len([r for r in results.values() if r is False])
    skipped = len([r for r in results.values() if r is None])
    
    for api_name, result in results.items():
        if result is True:
            print(f"✅ {api_name}: PASSED")
        elif result is False:
            print(f"❌ {api_name}: FAILED")
        else:
            print(f"⏭️  {api_name}: SKIPPED")
    
    print(f"\n📈 Results: {passed}/{total} passed, {failed} failed, {skipped} skipped")
    print("="*60)


def main():
    """Main test runner"""
    print("="*60)
    print("🧪 Product API Test Suite")
    print("="*60)
    
    # Parse command line argument
    api_to_test = sys.argv[1].lower() if len(sys.argv) > 1 else "all"
    
    results = {}
    
    if api_to_test in ["all", "serpapi"]:
        results["SerpAPI"] = test_serpapi()
    
    if api_to_test in ["all", "walmart"]:
        results["Walmart (RapidAPI)"] = test_walmart_api()
    
    if api_to_test in ["all", "amazon"]:
        results["Amazon (RapidAPI)"] = test_amazon_api()
    
    if api_to_test in ["all", "ebay"]:
        results["eBay"] = test_ebay_api()
    
    if not results:
        print(f"\n❌ Unknown API: {api_to_test}")
        print("Valid options: serpapi, walmart, amazon, ebay, all")
        return
    
    print_summary(results)


if __name__ == "__main__":
    main()
