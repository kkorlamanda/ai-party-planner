"""
Agent 3: Venue, Music & Food Agent
Finds venues, entertainment, and food options based on location and preferences.
"""
from typing import Dict, Any, List
from backend.agents.base_agent import BaseAgent, AgentResult, AgentStatus
from sqlalchemy.orm import Session
from backend.db_models import VenueOptionDB, FoodOptionDB, EntertainmentOptionDB
import os


class VenueFoodAgent(BaseAgent):
    """
    Agent 3: Venue, Music & Food
    
    Responsibilities:
    - Search for venues by location and capacity
    - Find music and entertainment options
    - Recommend food and beverage providers
    - Filter by budget and preferences
    
    APIs Used:
    - Google Places API (venues)
    - Yelp Fusion API (restaurants, catering)
    - Mock data for entertainment (can be enhanced)
    """
    
    def __init__(self, db: Session = None):
        super().__init__("VenueFoodAgent")
        self.db = db
        self.google_api_key = os.getenv("GOOGLE_PLACES_API_KEY", "")
        self.yelp_api_key = os.getenv("YELP_API_KEY", "")
    
    async def execute(self, input_data: Dict[str, Any], context: Dict[str, Any]) -> AgentResult:
        """
        Execute venue and food search logic.
        
        Input:
            input_data: Output from Agent 2 with party_outline and products
            context: Shared context with location, budget, etc.
        
        Output:
            {
                "venues": [...],
                "food_options": [...],
                "entertainment": [...],
                "total_venue_cost": 2000.00,
                "total_food_cost": 1500.00
            }
        """
        try:
            party_outline = input_data.get("party_outline", {})
            location = party_outline.get("location") or context.get("location", "")
            num_guests = party_outline.get("num_guests", 50)
            budget = party_outline.get("budget", 1000.0)
            theme = party_outline.get("theme", "")
            venue_requirements = party_outline.get("venue_requirements", {})
            food_preferences = party_outline.get("food_preferences", [])
            
            if not location:
                self.logger.warning("No location provided, using default")
                location = "New York, NY"
            
            self._log_progress(f"Searching venues in {location}", 10)
            
            # Search for venues
            venues = await self._search_venues(
                location=location,
                capacity=num_guests,
                budget=budget,
                requirements=venue_requirements
            )
            
            self._log_progress("Searching food and catering options", 40)
            
            # Search for food options
            food_options = await self._search_food_options(
                location=location,
                num_guests=num_guests,
                budget=budget,
                preferences=food_preferences
            )
            
            self._log_progress("Finding entertainment options", 70)
            
            # Get entertainment recommendations
            entertainment = await self._get_entertainment_options(
                theme=theme,
                budget=budget,
                location=location
            )
            
            self._log_progress("Calculating costs", 90)
            
            # Calculate estimated costs
            total_venue_cost = sum(v.get("estimated_cost", 0) for v in venues if v.get("estimated_cost"))
            total_food_cost = sum(
                f.get("price_per_person", 0) * num_guests 
                for f in food_options 
                if f.get("price_per_person")
            )
            
            self._log_progress("Venue and food search complete", 100)
            
            # Save to database if available
            if self.db and context.get("party_plan_id"):
                self._save_to_db(venues, food_options, entertainment, context["party_plan_id"])
            
            return AgentResult(
                status=AgentStatus.COMPLETED,
                data={
                    "venues": venues,
                    "food_options": food_options,
                    "entertainment": entertainment,
                    "total_venue_cost": total_venue_cost,
                    "total_food_cost": total_food_cost,
                    "venue_count": len(venues),
                    "food_option_count": len(food_options)
                },
                metadata={
                    "agent": self.name,
                    "location": location,
                    "num_guests": num_guests
                }
            )
            
        except Exception as e:
            self.logger.error(f"Venue/food search failed: {str(e)}", exc_info=True)
            raise
    
    async def _search_venues(
        self,
        location: str,
        capacity: int,
        budget: float,
        requirements: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Search for venues using Google Places API or mock data.
        TODO: Implement real Google Places API integration
        """
        # Mock venue data for now
        import random
        
        venue_types = ["Event Hall", "Restaurant", "Outdoor Space", "Community Center", "Hotel Ballroom"]
        venues = []
        
        for i in range(5):  # Return 5 venue options
            venue_type = random.choice(venue_types)
            base_cost = random.uniform(500, 3000)
            
            venue = {
                "venue_name": f"{venue_type} - {location}",
                "venue_type": venue_type.lower().replace(" ", "_"),
                "address": f"{random.randint(100, 999)} Main St, {location}",
                "city": location.split(",")[0] if "," in location else location,
                "price_range": "$" * random.randint(1, 4),
                "estimated_cost": round(base_cost, 2),
                "capacity": random.randint(capacity, capacity + 50),
                "phone": f"({random.randint(200, 999)}) {random.randint(200, 999)}-{random.randint(1000, 9999)}",
                "website": f"https://www.{venue_type.lower().replace(' ', '')}.com",
                "rating": round(random.uniform(3.5, 5.0), 1),
                "review_count": random.randint(50, 500),
                "amenities": random.sample([
                    "Parking", "Catering Kitchen", "AV Equipment", 
                    "Tables & Chairs", "Dance Floor", "Outdoor Area"
                ], k=random.randint(2, 4)),
                "photos": [f"https://via.placeholder.com/400?text=Venue+{i+1}"]
            }
            venues.append(venue)
        
        # Filter by budget (use 40% of budget for venue)
        venue_budget = budget * 0.4
        filtered_venues = [v for v in venues if v["estimated_cost"] <= venue_budget]
        
        return filtered_venues[:3]  # Return top 3
    
    async def _search_food_options(
        self,
        location: str,
        num_guests: int,
        budget: float,
        preferences: List[str]
    ) -> List[Dict[str, Any]]:
        """
        Search for food and catering options using Yelp API or mock data.
        TODO: Implement real Yelp Fusion API integration
        """
        # Mock food options
        import random
        
        provider_types = ["Catering", "Restaurant", "Food Truck", "Bakery"]
        cuisines = ["Italian", "Mexican", "American", "Asian", "Mediterranean"]
        
        food_options = []
        
        for i in range(4):  # Return 4 food options
            provider_type = random.choice(provider_types)
            cuisine = random.choice(cuisines)
            price_per_person = random.uniform(15, 50)
            
            option = {
                "provider_name": f"{cuisine} {provider_type} - {location}",
                "provider_type": provider_type.lower(),
                "cuisine_type": cuisine,
                "menu_items": [
                    f"{cuisine} Appetizer Platter",
                    f"{cuisine} Main Course",
                    f"{cuisine} Dessert",
                    "Beverages"
                ],
                "price_per_person": round(price_per_person, 2),
                "minimum_order": random.choice([10, 20, 30, 50]),
                "phone": f"({random.randint(200, 999)}) {random.randint(200, 999)}-{random.randint(1000, 9999)}",
                "website": f"https://www.{cuisine.lower()}{provider_type.lower()}.com",
                "rating": round(random.uniform(3.5, 5.0), 1)
            }
            food_options.append(option)
        
        # Filter by budget (use 30% of budget for food)
        food_budget_per_person = (budget * 0.3) / num_guests
        filtered_options = [f for f in food_options if f["price_per_person"] <= food_budget_per_person]
        
        return filtered_options[:3]  # Return top 3
    
    async def _get_entertainment_options(
        self,
        theme: str,
        budget: float,
        location: str
    ) -> List[Dict[str, Any]]:
        """
        Get entertainment and music recommendations.
        Mock data for now - can be enhanced with event APIs
        """
        import random
        
        entertainment_types = ["DJ", "Live Band", "Photo Booth", "Magician", "Karaoke"]
        
        options = []
        for ent_type in entertainment_types[:3]:  # Return 3 options
            cost = random.uniform(200, 1000)
            
            option = {
                "type": ent_type,
                "name": f"{ent_type} for {theme} Party",
                "estimated_cost": round(cost, 2),
                "duration": f"{random.choice([2, 3, 4])} hours",
                "description": f"Professional {ent_type.lower()} service perfect for {theme} themed parties",
                "contact": f"contact@{ent_type.lower().replace(' ', '')}.com"
            }
            options.append(option)
        
        return options
    
    def _save_to_db(
        self, 
        venues: List[Dict[str, Any]], 
        food_options: List[Dict[str, Any]], 
        entertainment: List[Dict[str, Any]],
        party_plan_id: int
    ):
        """Save venues, food options, and entertainment to database"""
        try:
            # Save venues
            for venue in venues:
                db_venue = VenueOptionDB(
                    party_plan_id=party_plan_id,
                    venue_name=venue["name"],
                    venue_type=venue["venue_type"],
                    address=venue.get("location", ""),
                    price_range=venue.get("price_range"),
                    estimated_cost=venue.get("price"),
                    capacity=venue.get("capacity"),
                    amenities=venue.get("amenities", []),
                    rating=venue.get("rating")
                )
                self.db.add(db_venue)
            
            # Save food options
            for food in food_options:
                db_food = FoodOptionDB(
                    party_plan_id=party_plan_id,
                    provider_name=food["name"],
                    provider_type="catering",  # Default for now
                    cuisine_type=food.get("cuisine_type"),
                    price_per_person=food.get("price_per_person"),
                    menu_items=food.get("menu_items", []),
                    rating=food.get("rating")
                )
                self.db.add(db_food)

            # Save entertainment options
            for ent in entertainment:
                db_ent = EntertainmentOptionDB(
                    party_plan_id=party_plan_id,
                    provider_name=ent.get("name", ""),
                    entertainment_type=ent.get("type", ""),
                    price=ent.get("price"),
                    specialties=ent.get("specialties", []),
                    rating=ent.get("rating")
                )
                self.db.add(db_ent)
            
            self.db.commit()
            self.logger.info(f"Saved venues, food, and entertainment to database")
        except Exception as e:
            self.logger.error(f"Failed to save to database: {str(e)}")
            self.db.rollback()
