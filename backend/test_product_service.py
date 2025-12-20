import asyncio
import logging
from backend.services.product_search_service import ProductSearchService

# Configure logging
logging.basicConfig(level=logging.INFO)

async def test_service():
    print("Testing ProductSearchService...")
    service = ProductSearchService()
    
    query = "party decorations"
    print(f"Searching for '{query}'...")
    
    # This calls search_products which now includes _search_ebay
    products = await service.search_products(query, max_results=4)
    
    print(f"Total products found: {len(products)}")
    for p in products:
        print(f"- [{p['retailer']}] {p['name']} (${p['price']}) [Source: {p.get('source', 'unknown')}]")

if __name__ == "__main__":
    asyncio.run(test_service())
