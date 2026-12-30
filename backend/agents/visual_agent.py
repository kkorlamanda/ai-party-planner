"""
Agent 4: AI Visual Generation Agent
Generates party scene visualizations using product images from Agent 2.
"""
from typing import Dict, Any, List
from backend.agents.base_agent import BaseAgent, AgentResult, AgentStatus
from backend.services.ai_service import AIService
from sqlalchemy.orm import Session
from backend.db_models import PartyPlanDB


class VisualGenerationAgent(BaseAgent):
    """
    Agent 4: AI Visual Generation
    
    Responsibilities:
    - Extract product images from Agent 2 results
    - Create composite prompts describing party scene
    - Generate AI visualizations of the party setup
    - Create multiple variations
    - Store generated images
    
    Uses: DALL-E or Imagen for image generation
    """
    
    def __init__(self, db: Session = None):
        super().__init__("VisualGenerationAgent")
        self.db = db
        self.ai_service = AIService()
    
    async def execute(self, input_data: Dict[str, Any], context: Dict[str, Any]) -> AgentResult:
        """
        Execute visual generation logic.
        
        Input:
            input_data: Output from Agent 3 with products, venues, food
            context: Shared context
        
        Output:
            {
                "generated_images": [
                    {
                        "url": "...",
                        "prompt": "...",
                        "type": "full_scene"
                    },
                    ...
                ],
                "product_collage_url": "...",
                "venue_visualization_url": "..."
            }
        """
        try:
            party_outline = input_data.get("party_outline", {})
            products = input_data.get("products", [])
            venues = input_data.get("venues", [])
            theme = party_outline.get("theme", "party")
            num_guests = party_outline.get("num_guests", 50)
            
            # Check for existing images to avoid regeneration loop
            if self.db and context.get("party_plan_id"):
                party_plan = self.db.query(PartyPlanDB).filter(PartyPlanDB.id == context["party_plan_id"]).first()
                if party_plan and party_plan.image_urls:
                    self.logger.info("Images already exist for this plan. Skipping regeneration.")
                    images = [{"url": url, "type": "existing"} for url in party_plan.image_urls]
                    return AgentResult(
                        status=AgentStatus.COMPLETED,
                        data={
                            "generated_images": images,
                            "image_count": len(images),
                            "primary_image": images[0]["url"]
                        },
                        metadata={
                            "agent": self.name,
                            "skipped": True,
                            "reason": "images_exist"
                        }
                    )
            
            self._log_progress("Analyzing products and venue", 10)
            
            # Extract product details for prompt
            product_descriptions = self._extract_product_descriptions(products)
            venue_description = self._extract_venue_description(venues)
            
            self._log_progress("Creating visualization prompts", 30)
            
            # Create prompts for different visualizations
            prompts = self._create_visualization_prompts(
                theme=theme,
                num_guests=num_guests,
                products=product_descriptions,
                venue=venue_description
            )
            
            self._log_progress("Generating AI visualizations", 50)
            
            # Generate images
            generated_images = []
            for i, prompt_data in enumerate(prompts):
                progress = 50 + int((i / len(prompts)) * 40)
                self._log_progress(f"Generating {prompt_data['type']} visualization", progress)
                
                try:
                    image_url = await self.ai_service.generate_image(prompt_data["prompt"])
                    generated_images.append({
                        "url": image_url,
                        "prompt": prompt_data["prompt"],
                        "type": prompt_data["type"]
                    })
                except Exception as e:
                    self.logger.warning(f"Failed to generate {prompt_data['type']}: {str(e)}")
            
            self._log_progress("Saving generated images", 95)
            
            # Save to database if available
            if self.db and context.get("party_plan_id") and generated_images:
                self._save_images_to_db(generated_images, context["party_plan_id"])
            
            self._log_progress("Visual generation complete", 100)
            
            return AgentResult(
                status=AgentStatus.COMPLETED,
                data={
                    "generated_images": generated_images,
                    "image_count": len(generated_images),
                    "primary_image": generated_images[0]["url"] if generated_images else None
                },
                metadata={
                    "agent": self.name,
                    "theme": theme,
                    "images_generated": len(generated_images)
                }
            )
            
        except Exception as e:
            self.logger.error(f"Visual generation failed: {str(e)}", exc_info=True)
            raise
    
    def _extract_product_descriptions(self, products: List[Dict[str, Any]]) -> str:
        """Extract product descriptions for prompt"""
        if not products:
            return "colorful party decorations"
        
        # Group by category
        by_category = {}
        for product in products[:15]:  # Limit to top 15 products
            category = product.get("category", "decorations")
            if category not in by_category:
                by_category[category] = []
            by_category[category].append(product.get("name", ""))
        
        # Create description
        descriptions = []
        for category, items in by_category.items():
            if items:
                descriptions.append(f"{category}: {', '.join(items[:5])}")
        
        return "; ".join(descriptions)
    
    def _extract_venue_description(self, venues: List[Dict[str, Any]]) -> str:
        """Extract venue description for prompt"""
        if not venues:
            return "elegant event space"
        
        venue = venues[0]  # Use first venue
        venue_type = venue.get("venue_type", "event hall").replace("_", " ")
        amenities = venue.get("amenities", [])
        
        description = f"{venue_type}"
        if amenities:
            description += f" with {', '.join(amenities[:3])}"
        
        return description
    
    def _create_visualization_prompts(
        self,
        theme: str,
        num_guests: int,
        products: str,
        venue: str
    ) -> List[Dict[str, str]]:
        """
        Create structured prompts for Venue and Food visualizations.
        """
        prompts = []
        
        # 1. Venue Image: No people, decorations, lighting, tables
        prompts.append({
            "type": "venue_view",
            "prompt": f"""Professional interior design photography of a party venue prepared for a {theme} event. 
There are NO PEOPLE in the scene. 
The room is empty but fully decorated with {products}. 
Soft ambient lighting, elegant table arrangements for {num_guests} guests, architectural view, wide angle shot. 
High end event photography, clean, symmetrical composition."""
        })
        
        # 2. Food Image: Themed cake, cupcakes, dessert table
        prompts.append({
            "type": "food_display",
            "prompt": f"""Close-up professional food photography of a dessert table for a {theme} party. 
Centerpiece is a magnificent {theme}-themed cake surrounded by matching cupcakes and treats. 
The table is beautifully arranged with decorations: {products}. 
Shallow depth of field, delicious textures, soft lighting, vibrant colors. 
No people, focus on the food arrangement."""
        })
        
        return prompts
    
    def _save_images_to_db(self, images: List[Dict[str, Any]], party_plan_id: int):
        """Save generated image URLs to party plan"""
        try:
            party_plan = self.db.query(PartyPlanDB).filter(PartyPlanDB.id == party_plan_id).first()
            if party_plan:
                # Add to existing image_urls or create new list
                existing_urls = party_plan.image_urls or []
                new_urls = [img["url"] for img in images]
                party_plan.image_urls = existing_urls + new_urls
                
                self.db.commit()
                self.logger.info(f"Saved {len(images)} generated images to party plan")
        except Exception as e:
            self.logger.error(f"Failed to save images to database: {str(e)}")
            self.db.rollback()
