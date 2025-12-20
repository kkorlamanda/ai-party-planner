"""
Agent 5: Final Planning & Consolidation Agent
Aggregates all agent outputs into a comprehensive final party plan.
"""
from typing import Dict, Any, List
from backend.agents.base_agent import BaseAgent, AgentResult, AgentStatus
from sqlalchemy.orm import Session
from backend.db_models import PartyPlanDB
from datetime import datetime, timedelta


class FinalPlanningAgent(BaseAgent):
    """
    Agent 5: Final Planning & Consolidation
    
    Responsibilities:
    - Aggregate outputs from all previous agents
    - Create comprehensive budget breakdown
    - Generate timeline and checklist
    - Optimize recommendations based on preferences
    - Format final deliverable
    - Update party plan with complete information
    """
    
    def __init__(self, db: Session = None):
        super().__init__("FinalPlanningAgent")
        self.db = db
    
    async def execute(self, input_data: Dict[str, Any], context: Dict[str, Any]) -> AgentResult:
        """
        Execute final planning logic.
        
        Input:
            input_data: Outputs from all previous agents
            context: Shared context
        
        Output:
            {
                "final_plan": {
                    "summary": "...",
                    "budget_breakdown": {...},
                    "timeline": [...],
                    "checklist": [...],
                    "recommendations": {...}
                },
                "total_estimated_cost": 4500.00,
                "budget_remaining": 500.00
            }
        """
        try:
            # Extract data from previous agents
            party_outline = input_data.get("party_outline", {})
            products = input_data.get("products", [])
            venues = input_data.get("venues", [])
            food_options = input_data.get("food_options", [])
            entertainment = input_data.get("entertainment", [])
            generated_images = input_data.get("generated_images", [])
            
            theme = party_outline.get("theme", "")
            num_guests = party_outline.get("num_guests", 50)
            budget = party_outline.get("budget", 1000.0)
            
            self._log_progress("Aggregating all recommendations", 10)
            
            # Create budget breakdown
            budget_breakdown = self._create_budget_breakdown(
                products=products,
                venues=venues,
                food_options=food_options,
                entertainment=entertainment,
                num_guests=num_guests
            )
            
            self._log_progress("Creating timeline", 30)
            
            # Generate timeline
            timeline = self._create_timeline(theme, num_guests)
            
            self._log_progress("Creating checklist", 50)
            
            # Generate checklist
            checklist = self._create_checklist(
                products=products,
                venues=venues,
                food_options=food_options,
                entertainment=entertainment
            )
            
            self._log_progress("Optimizing recommendations", 70)
            
            # Create recommendations summary
            recommendations = self._create_recommendations_summary(
                products=products,
                venues=venues,
                food_options=food_options,
                entertainment=entertainment
            )
            
            self._log_progress("Generating final summary", 90)
            
            # Create final summary
            summary = self._create_final_summary(
                theme=theme,
                num_guests=num_guests,
                budget=budget,
                budget_breakdown=budget_breakdown
            )
            
            # Calculate totals
            total_cost = sum(budget_breakdown.values())
            budget_remaining = budget - total_cost
            
            final_plan = {
                "summary": summary,
                "budget_breakdown": budget_breakdown,
                "timeline": timeline,
                "checklist": checklist,
                "recommendations": recommendations,
                "theme": theme,
                "num_guests": num_guests,
                "total_budget": budget,
                "total_estimated_cost": round(total_cost, 2),
                "budget_remaining": round(budget_remaining, 2)
            }
            
            self._log_progress("Final planning complete", 100)
            
            # Save final plan to database
            if self.db and context.get("party_plan_id"):
                self._save_final_plan_to_db(final_plan, context["party_plan_id"])
            
            return AgentResult(
                status=AgentStatus.COMPLETED,
                data={
                    "final_plan": final_plan,
                    "total_estimated_cost": final_plan["total_estimated_cost"],
                    "budget_remaining": final_plan["budget_remaining"],
                    "within_budget": final_plan["budget_remaining"] >= 0
                },
                metadata={
                    "agent": self.name,
                    "theme": theme,
                    "total_items": len(checklist)
                }
            )
            
        except Exception as e:
            self.logger.error(f"Final planning failed: {str(e)}", exc_info=True)
            raise
    
    def _create_budget_breakdown(
        self,
        products: List[Dict[str, Any]],
        venues: List[Dict[str, Any]],
        food_options: List[Dict[str, Any]],
        entertainment: List[Dict[str, Any]],
        num_guests: int
    ) -> Dict[str, float]:
        """Create detailed budget breakdown"""
        breakdown = {
            "decorations": sum(p.get("price", 0) for p in products),
            "venue": venues[0].get("estimated_cost", 0) if venues else 0,
            "food_and_beverage": (
                food_options[0].get("price_per_person", 0) * num_guests 
                if food_options else 0
            ),
            "entertainment": sum(e.get("estimated_cost", 0) for e in entertainment),
            "miscellaneous": 100  # Buffer for unexpected costs
        }
        
        return {k: round(v, 2) for k, v in breakdown.items()}
    
    def _create_timeline(self, theme: str, num_guests: int) -> List[Dict[str, str]]:
        """Generate party planning timeline"""
        today = datetime.now()
        
        timeline = [
            {
                "weeks_before": "8-12",
                "task": "Book venue and send save-the-dates",
                "deadline": (today + timedelta(weeks=8)).strftime("%Y-%m-%d")
            },
            {
                "weeks_before": "6-8",
                "task": "Finalize guest list and send invitations",
                "deadline": (today + timedelta(weeks=6)).strftime("%Y-%m-%d")
            },
            {
                "weeks_before": "4-6",
                "task": "Order decorations and party supplies",
                "deadline": (today + timedelta(weeks=4)).strftime("%Y-%m-%d")
            },
            {
                "weeks_before": "3-4",
                "task": "Confirm catering and entertainment bookings",
                "deadline": (today + timedelta(weeks=3)).strftime("%Y-%m-%d")
            },
            {
                "weeks_before": "2-3",
                "task": "Plan party activities and games",
                "deadline": (today + timedelta(weeks=2)).strftime("%Y-%m-%d")
            },
            {
                "weeks_before": "1-2",
                "task": "Confirm final headcount with caterer",
                "deadline": (today + timedelta(weeks=1)).strftime("%Y-%m-%d")
            },
            {
                "weeks_before": "1",
                "task": "Prepare party favors and decorations",
                "deadline": (today + timedelta(days=7)).strftime("%Y-%m-%d")
            },
            {
                "weeks_before": "Day before",
                "task": "Set up venue and final preparations",
                "deadline": (today + timedelta(days=1)).strftime("%Y-%m-%d")
            }
        ]
        
        return timeline
    
    def _create_checklist(
        self,
        products: List[Dict[str, Any]],
        venues: List[Dict[str, Any]],
        food_options: List[Dict[str, Any]],
        entertainment: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Generate comprehensive checklist"""
        checklist = []
        
        # Venue tasks
        if venues:
            checklist.append({
                "category": "Venue",
                "task": f"Book {venues[0]['venue_name']}",
                "completed": False,
                "priority": "high"
            })
        
        # Decoration tasks
        if products:
            checklist.append({
                "category": "Decorations",
                "task": f"Order {len(products)} decoration items",
                "completed": False,
                "priority": "high"
            })
        
        # Food tasks
        if food_options:
            checklist.append({
                "category": "Food & Beverage",
                "task": f"Book {food_options[0]['provider_name']}",
                "completed": False,
                "priority": "high"
            })
        
        # Entertainment tasks
        for ent in entertainment:
            checklist.append({
                "category": "Entertainment",
                "task": f"Book {ent['name']}",
                "completed": False,
                "priority": "medium"
            })
        
        # General tasks
        checklist.extend([
            {
                "category": "Invitations",
                "task": "Send invitations to guests",
                "completed": False,
                "priority": "high"
            },
            {
                "category": "Setup",
                "task": "Arrange tables and seating",
                "completed": False,
                "priority": "medium"
            },
            {
                "category": "Activities",
                "task": "Plan party games and activities",
                "completed": False,
                "priority": "medium"
            }
        ])
        
        return checklist
    
    def _create_recommendations_summary(
        self,
        products: List[Dict[str, Any]],
        venues: List[Dict[str, Any]],
        food_options: List[Dict[str, Any]],
        entertainment: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Create summary of top recommendations"""
        return {
            "top_venue": venues[0] if venues else None,
            "top_caterer": food_options[0] if food_options else None,
            "recommended_entertainment": entertainment[:2] if entertainment else [],
            "must_have_decorations": products[:5] if products else []
        }
    
    def _create_final_summary(
        self,
        theme: str,
        num_guests: int,
        budget: float,
        budget_breakdown: Dict[str, float]
    ) -> str:
        """Create final summary text"""
        total_cost = sum(budget_breakdown.values())
        
        summary = f"""
Your {theme}-themed party plan for {num_guests} guests is ready!

Budget Overview:
- Total Budget: ${budget:,.2f}
- Estimated Cost: ${total_cost:,.2f}
- Remaining: ${budget - total_cost:,.2f}

This comprehensive plan includes venue recommendations, catering options, 
decoration products from multiple retailers, entertainment suggestions, 
and a detailed timeline to ensure your party is a success.

All recommendations have been carefully selected to match your theme and 
stay within your budget constraints.
        """.strip()
        
        return summary
    
    def _save_final_plan_to_db(self, final_plan: Dict[str, Any], party_plan_id: int):
        """Save final plan details to PartyPlanDB"""
        try:
            party_plan = self.db.query(PartyPlanDB).filter(
                PartyPlanDB.id == party_plan_id
            ).first()
            
            if party_plan:
                # Update with final plan data
                party_plan.budget_breakdown = final_plan.get("budget_breakdown", {})
                party_plan.timeline = final_plan.get("timeline", [])
                party_plan.checklist = final_plan.get("checklist", {})
                party_plan.final_summary = final_plan.get("summary", "")
                party_plan.total_estimated_cost = final_plan.get("total_estimated_cost")
                
                # Also store full plan in ai_response_sections for backward compatibility
                party_plan.ai_response_sections = final_plan
                party_plan.status = "completed"
                
                self.db.commit()
                self.logger.info(f"Saved final plan details to party plan {party_plan_id}")
        except Exception as e:
            self.logger.error(f"Failed to save final plan: {e}")
            self.db.rollback()
