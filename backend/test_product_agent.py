#!/usr/bin/env python3
"""
Test ProductSearchAgent with real API integration
"""
import asyncio
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.agents.product_agent import ProductSearchAgent


async def test_product_search():
    print("=" * 80)
    print("🧪 Testing ProductSearchAgent with Real APIs")
    print("=" * 80)
    
    # Create agent
    agent = ProductSearchAgent()
    
    # Test input from Agent 1
    input_data = {
        "party_outline": {
            "theme": "space",
            "num_guests": 50,
            "budget": 5000.0,
            "location": "NYC",
            "decoration_needs": [
                "balloons",
                "banner",
                "tablecloth",
                "centerpieces"
            ]
        }
    }
    
    context = {
        "budget": 5000.0,
        "location": "NYC"
    }
    
    print("\n📥 Input:")
    print(f"Theme: {input_data['party_outline']['theme']}")
    print(f"Budget: ${input_data['party_outline']['budget']}")
    print(f"Decoration needs: {input_data['party_outline']['decoration_needs']}")
    
    print("\n🔍 Searching for products...")
    
    try:
        result = await agent.execute(input_data, context)
        
        print(f"\n✅ Status: {result.status}")
        print(f"\n📦 Products Found: {result.data['product_count']}")
        print(f"💰 Total Estimated Cost: ${result.data['total_estimated_cost']:.2f}")
        
        print("\n📋 Product Details:")
        for i, product in enumerate(result.data['products'][:10], 1):
            print(f"\n{i}. {product['name'][:60]}")
            print(f"   💵 ${product['price']:.2f} | 🏪 {product['retailer']}")
            print(f"   ⭐ {product.get('rating', 'N/A')} | 📦 {product['category']}")
            if product.get('url'):
                print(f"   🔗 {product['url'][:70]}...")
        
        print("\n📊 Products by Category:")
        for category, products in result.data['products_by_category'].items():
            print(f"  {category}: {len(products)} items")
        
        print("\n" + "=" * 80)
        print("✅ Test completed successfully!")
        print("=" * 80)
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(test_product_search())
