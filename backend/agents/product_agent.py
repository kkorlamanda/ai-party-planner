"""
Agent 2: Product Search Agent
Finds decoration products from major retailers.
"""
from typing import Dict, Any, List
from backend.agents.base_agent import BaseAgent, AgentResult, AgentStatus
from backend.services.product_search_service import ProductSearchService
from sqlalchemy.orm import Session
from backend.db_models import ProductRecommendationDB


class ProductSearchAgent(BaseAgent):
    """
    Agent 2: Product Search
    
    Responsibilities:
    - Parse decoration needs from Agent 1
    - Search multiple retailers for matching products
    - Filter by budget constraints
    - Return product recommendations with images, prices, links
    
    Retailers: Amazon, Walmart, Target, Sam's Club, BJ's, Costco, 
               Party City, Dollar Tree, Dollar General
    """
    
    def __init__(self, db: Session = None):
        super().__init__("ProductSearchAgent")
        self.db = db
        self.product_service = ProductSearchService()
        self.retailers = [
            "Amazon", "Walmart", "Target", "Sam's Club", "BJ's Wholesale",
            "Costco", "Party City", "Dollar Tree", "Dollar General"
        ]
    
    async def execute(self, input_data: Dict[str, Any], context: Dict[str, Any]) -> AgentResult:
        """
        Execute product search logic.
        
        Input:
            input_data: Output from Agent 1 with party_outline
            context: Shared context
        
        Output:
            {
                "products": [
                    {
                        "name": "...",
                        "retailer": "...",
                        "price": 12.99,
                        "url": "...",
                        "image_url": "...",
                        "category": "decorations"
                    },
                    ...
                ],
                "total_estimated_cost": 450.00,
                "products_by_category": {...}
            }
        """
        try:
            party_outline = input_data.get("party_outline", {})
            decoration_needs = party_outline.get("decoration_needs", [])
            budget = party_outline.get("budget", 1000.0)
            theme = party_outline.get("theme", "")
            
            if not decoration_needs:
                self.logger.warning("No decoration needs found, generating generic recommendations")
                decoration_needs = self._generate_generic_decorations(theme)
            
            self._log_progress(f"Searching for {len(decoration_needs)} decoration items", 10)
            
            all_products = []
            
            # Search for each decoration item
            for i, item in enumerate(decoration_needs):
                progress = 10 + int((i / len(decoration_needs)) * 70)
                self._log_progress(f"Searching for: {item}", progress)
                
                # Search across retailers using real APIs
                products = await self._search_product(item, theme, budget)
                all_products.extend(products)
            
            self._log_progress("Filtering and organizing products", 85)
            
            # Filter by budget and organize
            filtered_products = self._filter_by_budget(all_products, budget)
            products_by_category = self._organize_by_category(filtered_products)
            total_cost = sum(p["price"] for p in filtered_products)
            
            self._log_progress("Product search complete", 100)
            
            # Save to database if available
            if self.db and context.get("party_plan_id"):
                self._save_products_to_db(filtered_products, context["party_plan_id"])
            
            return AgentResult(
                status=AgentStatus.COMPLETED,
                data={
                    "products": filtered_products,
                    "total_estimated_cost": total_cost,
                    "products_by_category": products_by_category,
                    "product_count": len(filtered_products)
                },
                metadata={
                    "agent": self.name,
                    "items_searched": len(decoration_needs),
                    "products_found": len(filtered_products)
                }
            )
            
        except Exception as e:
            self.logger.error(f"Product search failed: {str(e)}", exc_info=True)
            raise
    
    async def _search_product(self, item: str, theme: str, budget: float) -> List[Dict[str, Any]]:
        """
        Search for a product across retailers using real APIs.
        """
        try:
            # Create search query
            search_query = f"{theme} {item}" if theme else item
            
            # Calculate max price per item (use portion of budget)
            max_price = budget * 0.05  # Max 5% of budget per item
            
            # Search using ProductSearchService
            products = await self.product_service.search_products(
                query=search_query,
                max_results=4,  # Get top 4 results per item
                max_price=max_price
            )
            
            # Add category to each product
            for product in products:
                product["category"] = self._categorize_item(item)
            
            return products
            
        except Exception as e:
            self.logger.warning(f"Failed to search for '{item}': {e}")
            return []
    
    def _categorize_item(self, item: str) -> str:
        """Categorize decoration item"""
        item_lower = item.lower()
        
        if any(word in item_lower for word in ["balloon", "banner", "streamer", "confetti"]):
            return "decorations"
        elif any(word in item_lower for word in ["plate", "cup", "napkin", "utensil", "tablecloth"]):
            return "tableware"
        elif any(word in item_lower for word in ["favor", "gift", "goodie"]):
            return "party_favors"
        elif any(word in item_lower for word in ["candle", "centerpiece"]):
            return "centerpieces"
        else:
            return "decorations"
    
    def _filter_by_budget(self, products: List[Dict[str, Any]], budget: float) -> List[Dict[str, Any]]:
        """Filter products to fit within budget"""
        # Sort by price (cheapest first)
        sorted_products = sorted(products, key=lambda p: p["price"])
        
        # Select products that fit budget
        selected = []
        total = 0
        
        for product in sorted_products:
            if total + product["price"] <= budget * 0.3:  # Use 30% of budget for decorations
                selected.append(product)
                total += product["price"]
        
        return selected
    
    def _organize_by_category(self, products: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """Organize products by category"""
        by_category = {}
        
        for product in products:
            category = product["category"]
            if category not in by_category:
                by_category[category] = []
            by_category[category].append(product)
        
        return by_category
    
    def _generate_generic_decorations(self, theme: str) -> List[str]:
        """Generate generic decoration list if none provided"""
        return [
            f"{theme} balloons",
            f"{theme} banner",
            f"{theme} tablecloth",
            "paper plates",
            "cups",
            "napkins",
            "streamers",
            "centerpieces"
        ]
    
    def _save_products_to_db(self, products: List[Dict[str, Any]], party_plan_id: int):
        """Save product recommendations to database"""
        try:
            for product in products:
                db_product = ProductRecommendationDB(
                    party_plan_id=party_plan_id,
                    product_name=product["name"],
                    retailer=product["retailer"],
                    price=product["price"],
                    product_url=product["url"],
                    image_url=product["image_url"],
                    category=product["category"],
                    rating=product.get("rating"),
                    in_stock=product.get("in_stock", True)
                )
                self.db.add(db_product)
            
            self.db.commit()
            self.logger.info(f"Saved {len(products)} products to database")
        except Exception as e:
            self.logger.error(f"Failed to save products to database: {str(e)}")
            self.db.rollback()
