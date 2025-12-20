"""
Product Search Service
Integrates with multiple product APIs (SerpAPI, Amazon, Walmart)
"""
import os
import requests
from typing import List, Dict, Any, Optional
import logging
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


class ProductSearchService:
    """Service for searching products across multiple retailers"""
    
    def __init__(self):
        self.serp_api_key = os.getenv("SERP_API_KEY")
        self.rapidapi_key = os.getenv("RAPIDAPI_KEY")
        self.amazon_host = os.getenv("AMAZON_API_HOST", "real-time-amazon-data.p.rapidapi.com")
        self.walmart_host = os.getenv("WALMART_API_HOST", "walmart28.p.rapidapi.com")
    
    async def search_products(
        self,
        query: str,
        max_results: int = 10,
        max_price: Optional[float] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for products across multiple sources.
        
        Args:
            query: Search query (e.g., "space balloons")
            max_results: Maximum number of results to return
            max_price: Optional maximum price filter
        
        Returns:
            List of product dictionaries
        """
        all_products = []
        
        # Search Google Shopping via SerpAPI
        if self.serp_api_key:
            # Request full max_results from each to have a better pool to sort/filter from
            serp_products = await self._search_serpapi(query, max_results)
            all_products.extend(serp_products)
        
        # Search Amazon via RapidAPI
        if self.rapidapi_key:
            amazon_products = await self._search_amazon(query, max_results)
            all_products.extend(amazon_products)
            
        # Search eBay
        ebay_products = await self._search_ebay(query, max_results)
        all_products.extend(ebay_products)
        
        # Filter by price if specified
        if max_price:
            all_products = [p for p in all_products if p.get("price", 0) <= max_price]
        
        # Sort by price (cheapest first) and limit results
        all_products.sort(key=lambda p: p.get("price", float('inf')))
        
        return all_products[:max_results]
    
    async def _search_serpapi(self, query: str, max_results: int) -> List[Dict[str, Any]]:
        """Search Google Shopping via SerpAPI"""
        try:
            url = "https://serpapi.com/search.json"
            params = {
                "engine": "google_shopping",
                "q": query,
                "api_key": self.serp_api_key,
                "num": max_results
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                products = []
                
                for item in data.get("shopping_results", [])[:max_results]:
                    # Extract price
                    price_str = item.get("price", "$0")
                    try:
                        price = float(price_str.replace("$", "").replace(",", ""))
                    except:
                        price = 0.0
                    
                    product = {
                        "name": item.get("title", ""),
                        "retailer": item.get("source", "Google Shopping"),
                        "price": price,
                        "url": item.get("link", ""),
                        "image_url": item.get("thumbnail", ""),
                        "rating": self._parse_rating(item.get("rating")),
                        "in_stock": True,
                        "source": "serpapi"
                    }
                    products.append(product)
                
                logger.info(f"SerpAPI found {len(products)} products for '{query}'")
                return products
            else:
                logger.warning(f"SerpAPI returned status {response.status_code}")
                return []
                
        except Exception as e:
            logger.error(f"SerpAPI search failed: {e}")
            return []
    
    async def _search_amazon(self, query: str, max_results: int) -> List[Dict[str, Any]]:
        """Search Amazon via RapidAPI"""
        try:
            url = f"https://{self.amazon_host}/search"
            headers = {
                "X-RapidAPI-Key": self.rapidapi_key,
                "X-RapidAPI-Host": self.amazon_host
            }
            params = {
                "query": query,
                "page": "1",
                "country": "US",
                "sort_by": "RELEVANCE"
            }
            
            response = requests.get(url, headers=headers, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                products = []
                
                items = data.get("data", {}).get("products", [])
                for item in items[:max_results]:
                    # Extract price
                    price_str = item.get("product_price", "$0")
                    try:
                        price = float(price_str.replace("$", "").replace(",", ""))
                    except:
                        price = 0.0
                    
                    product = {
                        "name": item.get("product_title", ""),
                        "retailer": "Amazon",
                        "price": price,
                        "url": item.get("product_url", ""),
                        "image_url": item.get("product_photo", ""),
                        "rating": self._parse_rating(item.get("product_star_rating")),
                        "in_stock": item.get("is_prime", False) or True,
                        "source": "amazon"
                    }
                    products.append(product)
                
                logger.info(f"Amazon API found {len(products)} products for '{query}'")
                return products
            else:
                logger.warning(f"Amazon API returned status {response.status_code}")
                return []
                
        except Exception as e:
            logger.error(f"Amazon API search failed: {e}")
            return []
    
    def _parse_rating(self, rating_value: Any) -> Optional[float]:
        """Parse rating from various formats"""
        if rating_value is None:
            return None
        
        try:
            if isinstance(rating_value, (int, float)):
                return float(rating_value)
            elif isinstance(rating_value, str):
                # Extract first number from string
                import re
                match = re.search(r'(\d+\.?\d*)', rating_value)
                if match:
                    return float(match.group(1))
        except:
            pass
        
        return None

    async def _search_ebay(self, query: str, max_results: int) -> List[Dict[str, Any]]:
        """Search eBay via Browse API"""
        try:
            client_id = os.getenv("EBAY_CLIENT_ID")
            client_secret = os.getenv("EBAY_CLIENT_SECRET")
            
            if not client_id or not client_secret:
                return []
                
            # Get Token
            token = self._get_ebay_token(client_id, client_secret)
            if not token:
                logger.warning("Failed to get eBay token")
                return []
            
            # Search
            base_url = "https://api.sandbox.ebay.com" if "SBX" in client_id else "https://api.ebay.com"
            url = f"{base_url}/buy/browse/v1/item_summary/search"
            
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "X-EBAY-C-MARKETPLACE-ID": "EBAY_US"
            }
            
            params = {
                "q": query,
                "limit": max_results
            }
            
            response = requests.get(url, headers=headers, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                products = []
                
                for item in data.get("itemSummaries", []):
                    # Extract price
                    price_val = 0.0
                    if "price" in item and "value" in item["price"]:
                        try:
                            price_val = float(item["price"]["value"])
                        except:
                            pass
                            
                    image_url = ""
                    if "image" in item and "imageUrl" in item["image"]:
                        image_url = item["image"]["imageUrl"]
                    
                    product = {
                        "name": item.get("title", ""),
                        "retailer": "eBay",
                        "price": price_val,
                        "url": item.get("itemWebUrl", ""),
                        "image_url": image_url,
                        "rating": None, # eBay search summary often lacks simple rating
                        "in_stock": True,
                        "source": "ebay"
                    }
                    products.append(product)
                
                logger.info(f"eBay found {len(products)} products for '{query}'")
                return products
            else:
                logger.warning(f"eBay API returned status {response.status_code}: {response.text[:100]}")
                return []
                
        except Exception as e:
            logger.error(f"eBay search failed: {e}")
            return []

    def _get_ebay_token(self, client_id: str, client_secret: str) -> Optional[str]:
        """Get eBay OAuth token"""
        try:
            # Simple caching could go here, but for now just fetch
            import base64
            
            base_url = "https://api.sandbox.ebay.com" if "SBX" in client_id else "https://api.ebay.com"
            url = f"{base_url}/identity/v1/oauth2/token"
            
            creds = f"{client_id}:{client_secret}"
            b64_creds = base64.b64encode(creds.encode()).decode()
            
            headers = {
                "Authorization": f"Basic {b64_creds}",
                "Content-Type": "application/x-www-form-urlencoded"
            }
            
            data = {
                "grant_type": "client_credentials",
                "scope": "https://api.ebay.com/oauth/api_scope"
            }
            
            response = requests.post(url, headers=headers, data=data, timeout=5)
            if response.status_code == 200:
                return response.json().get("access_token")
            else:
                logger.error(f"eBay Token Error: {response.text}")
                return None
        except Exception as e:
            logger.error(f"eBay Token Exception: {e}")
            return None
