"""
Agent 1: Chat & Planning Agent
Handles user input and generates initial party plan outline.
"""
from typing import Dict, Any
from backend.agents.base_agent import BaseAgent, AgentResult, AgentStatus
from backend.services.ai_service import AIService
from backend.services.context_extractor import ContextExtractor
from backend.services.response_parser import ResponseParser


class ChatPlanningAgent(BaseAgent):
    """
    Agent 1: Chat & Planning
    
    Responsibilities:
    - Parse user input
    - Extract party requirements (theme, budget, guests, location, preferences)
    - Generate initial party plan outline
    - Structure data for subsequent agents
    """
    
    def __init__(self):
        super().__init__("ChatPlanningAgent")
        self.ai_service = AIService()
        self.context_extractor = ContextExtractor()
        self.response_parser = ResponseParser()
    
    async def execute(self, input_data: Dict[str, Any], context: Dict[str, Any]) -> AgentResult:
        """
        Execute chat and planning logic.
        
        Input:
            input_data: {"user_input": "..."}
            context: {"budget": 5000, "location": "NYC", ...}
        
        Output:
            {
                "user_input": "original input",
                "extracted_context": {...},
                "ai_response_raw": "...",
                "ai_response_sections": {...},
                "party_outline": {
                    "theme": "...",
                    "num_guests": 50,
                    "budget": 5000,
                    "location": "...",
                    "decoration_needs": [...],
                    "food_preferences": [...],
                    "venue_requirements": {...},
                    "entertainment_needs": [...]
                }
            }
        """
        try:
            user_input = input_data.get("user_input", "")
            if not user_input:
                raise ValueError("user_input is required")
            
            self._log_progress("Extracting context from user input", 10)
            
            # Extract context from user message
            existing_context = context.copy()
            extracted_context = await self.context_extractor.extract_context(
                user_input,
                existing_context
            )
            
            self._log_progress("Generating party plan outline", 30)
            
            # Generate AI response with context
            context_str = f"\nCurrent party context: {extracted_context}" if extracted_context else ""
            prompt = f"""{user_input}{context_str}

Please provide a comprehensive party plan including:
1. Theme and overall concept
2. Decoration recommendations (be specific about items needed)
3. Venue suggestions and requirements
4. Food and beverage recommendations
5. Music and entertainment ideas
6. Timeline and checklist
7. Budget breakdown
"""
            
            ai_response = await self.ai_service.generate_text(prompt)
            
            self._log_progress("Parsing AI response", 60)
            
            # Parse response into structured sections
            parsed_sections = self.response_parser.parse_response(ai_response)
            
            self._log_progress("Creating party outline", 80)
            
            # Create structured party outline for next agents
            party_outline = self._create_party_outline(extracted_context, parsed_sections)
            
            self._log_progress("Chat planning complete", 100)
            
            return AgentResult(
                status=AgentStatus.COMPLETED,
                data={
                    "user_input": user_input,
                    "extracted_context": extracted_context,
                    "ai_response_raw": ai_response,
                    "ai_response_sections": parsed_sections,
                    "party_outline": party_outline
                },
                metadata={
                    "agent": self.name,
                    "theme": extracted_context.get("theme"),
                    "budget": extracted_context.get("budget")
                }
            )
            
        except Exception as e:
            self.logger.error(f"Chat planning failed: {str(e)}", exc_info=True)
            raise
    
    def _create_party_outline(self, context: Dict[str, Any], sections: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create structured party outline from context and parsed sections.
        This outline will guide subsequent agents.
        """
        outline = {
            "theme": context.get("theme", ""),
            "num_guests": context.get("num_guests"),
            "budget": context.get("budget", 1000.0),
            "location": context.get("location", ""),
            "preferences": context.get("preferences", {}),
            
            # Extract specific needs for other agents
            "decoration_needs": self._extract_decoration_needs(sections),
            "food_preferences": self._extract_food_preferences(sections),
            "venue_requirements": self._extract_venue_requirements(context, sections),
            "entertainment_needs": self._extract_entertainment_needs(sections)
        }
        
        return outline
    
    def _extract_decoration_needs(self, sections: Dict[str, Any]) -> list:
        """Extract decoration items from parsed sections"""
        decoration_needs = []
        
        # Look for decoration-related sections
        decorations_text = sections.get("decorations", "") or sections.get("decor", "")
        if decorations_text:
            # Handle both string and list types
            if isinstance(decorations_text, list):
                decoration_needs = decorations_text
            elif isinstance(decorations_text, str):
                # Simple extraction - split by common delimiters
                items = decorations_text.replace("\n", ",").split(",")
                decoration_needs = [item.strip() for item in items if item.strip()]
        
        return decoration_needs[:20]  # Limit to top 20 items
    
    def _extract_food_preferences(self, sections: Dict[str, Any]) -> list:
        """Extract food preferences from parsed sections"""
        food_prefs = []
        
        food_text = sections.get("food", "") or sections.get("menu", "") or sections.get("catering", "")
        if food_text:
            # Handle both string and list types
            if isinstance(food_text, list):
                food_prefs = food_text
            elif isinstance(food_text, str):
                items = food_text.replace("\n", ",").split(",")
                food_prefs = [item.strip() for item in items if item.strip()]
        
        return food_prefs[:15]  # Limit to top 15 items
    
    def _extract_venue_requirements(self, context: Dict[str, Any], sections: Dict[str, Any]) -> Dict[str, Any]:
        """Extract venue requirements"""
        venue_text = sections.get("venue", "") or sections.get("location", "")
        
        return {
            "location": context.get("location", ""),
            "capacity": context.get("num_guests"),
            "indoor_outdoor": "any",  # Could be extracted from text
            "requirements": venue_text
        }
    
    def _extract_entertainment_needs(self, sections: Dict[str, Any]) -> list:
        """Extract entertainment needs"""
        entertainment = []
        
        ent_text = sections.get("entertainment", "") or sections.get("music", "") or sections.get("activities", "")
        if ent_text:
            # Handle both string and list types
            if isinstance(ent_text, list):
                entertainment = ent_text
            elif isinstance(ent_text, str):
                items = ent_text.replace("\n", ",").split(",")
                entertainment = [item.strip() for item in items if item.strip()]
        
        return entertainment[:10]  # Limit to top 10 items
