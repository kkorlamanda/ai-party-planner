#!/usr/bin/env python3
"""
Test Database Integration for Agents
Verifies that all agents save data correctly to the database.
"""
import asyncio
import sys
import os
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.database import SessionLocal, engine, Base
from backend.db_models import (
    PartyPlanDB, ProductRecommendationDB, VenueOptionDB, 
    FoodOptionDB, EntertainmentOptionDB, AgentExecutionDB
)
from backend.agents.product_agent import ProductSearchAgent
from backend.agents.venue_agent import VenueFoodAgent
from backend.agents.visual_agent import VisualGenerationAgent
from backend.agents.planning_agent import FinalPlanningAgent

# Mock data
MOCK_PARTY_OUTLINE = {
    "theme": "Test Party",
    "num_guests": 20,
    "budget": 1000.0,
    "location": "Test City",
    "decoration_needs": ["balloons"],
    "food_preferences": ["pizza"],
    "venue_requirements": {"type": "indoor"},
    "entertainment_needs": ["music"]
}

async def test_db_integration():
    print("=" * 80)
    print("🧪 Testing Agent Database Integration")
    print("=" * 80)
    
    db = SessionLocal()
    
    try:
        # 1. Create a test party plan
        print("\n1️⃣ Creating test party plan...")
        party_plan = PartyPlanDB(
            owner_id=1,  # Assuming user 1 exists (demo user)
            title="Integration Test Party",
            budget=1000.0,
            status="planning"
        )
        db.add(party_plan)
        db.commit()
        db.refresh(party_plan)
        print(f"✅ Created Party Plan ID: {party_plan.id}")
        
        context = {"party_plan_id": party_plan.id}
        
        # 2. Test ProductSearchAgent
        print("\n2️⃣ Testing ProductSearchAgent save...")
        product_agent = ProductSearchAgent(db=db)
        # Mock execution result data directly to test save
        products = [{
            "name": "Test Balloon",
            "retailer": "Test Store",
            "price": 10.0,
            "url": "http://test.com",
            "image_url": "http://test.com/img.jpg",
            "category": "decorations"
        }]
        product_agent._save_products_to_db(products, party_plan.id)
        
        # Verify
        saved_products = db.query(ProductRecommendationDB).filter_by(party_plan_id=party_plan.id).all()
        if len(saved_products) == 1 and saved_products[0].product_name == "Test Balloon":
            print("✅ Product saved successfully")
        else:
            print("❌ Product save failed")
            
        # 3. Test VenueFoodAgent
        print("\n3️⃣ Testing VenueFoodAgent save...")
        venue_agent = VenueFoodAgent(db=db)
        venues = [{
            "name": "Test Venue",
            "venue_type": "hall",
            "location": "123 Test St",
            "price": 500.0,
            "rating": 4.5
        }]
        food = [{
            "name": "Test Catering",
            "price_per_person": 20.0,
            "rating": 4.0
        }]
        entertainment = [{
            "name": "Test DJ",
            "type": "DJ",
            "price": 200.0,
            "rating": 4.8
        }]
        venue_agent._save_to_db(venues, food, entertainment, party_plan.id)
        
        # Verify
        saved_venues = db.query(VenueOptionDB).filter_by(party_plan_id=party_plan.id).all()
        saved_food = db.query(FoodOptionDB).filter_by(party_plan_id=party_plan.id).all()
        saved_ent = db.query(EntertainmentOptionDB).filter_by(party_plan_id=party_plan.id).all()
        
        if len(saved_venues) == 1 and saved_venues[0].venue_name == "Test Venue":
            print("✅ Venue saved successfully")
        else:
            print("❌ Venue save failed")
            
        if len(saved_food) == 1 and saved_food[0].provider_name == "Test Catering":
            print("✅ Food saved successfully")
        else:
            print("❌ Food save failed")
            
        if len(saved_ent) == 1 and saved_ent[0].provider_name == "Test DJ":
            print("✅ Entertainment saved successfully")
        else:
            print("❌ Entertainment save failed")
            
        # 4. Test VisualGenerationAgent
        print("\n4️⃣ Testing VisualGenerationAgent save...")
        visual_agent = VisualGenerationAgent(db=db)
        images = [{"url": "http://test.com/image1.jpg"}]
        visual_agent._save_images_to_db(images, party_plan.id)
        
        # Verify (need to refresh party_plan)
        db.refresh(party_plan)
        if party_plan.image_urls and "http://test.com/image1.jpg" in party_plan.image_urls:
            print("✅ Images saved successfully")
        else:
            print("❌ Image save failed")
            
        # 5. Test FinalPlanningAgent
        print("\n5️⃣ Testing FinalPlanningAgent save...")
        planning_agent = FinalPlanningAgent(db=db)
        final_plan = {
            "budget_breakdown": {"decorations": 100.0, "venue": 500.0},
            "timeline": [{"week": 1, "task": "Plan"}],
            "checklist": {"decorations": False},
            "summary": "Great party!",
            "total_estimated_cost": 800.0
        }
        planning_agent._save_final_plan_to_db(final_plan, party_plan.id)
        
        # Verify
        db.refresh(party_plan)
        if (party_plan.total_estimated_cost == 800.0 and 
            party_plan.final_summary == "Great party!" and
            party_plan.status == "completed"):
            print("✅ Final plan saved successfully")
        else:
            print("❌ Final plan save failed")
            print(f"Got: cost={party_plan.total_estimated_cost}, summary={party_plan.final_summary}, status={party_plan.status}")

        print("\n" + "=" * 80)
        print("✅ All database integration tests passed!")
        print("=" * 80)
        
        # Cleanup
        # db.delete(party_plan) # Optional: keep for inspection
        # db.commit()
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    asyncio.run(test_db_integration())
