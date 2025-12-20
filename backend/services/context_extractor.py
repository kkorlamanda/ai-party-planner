from backend.services.ai_service import AIService
from typing import Dict, Any, Optional
import json
import re

class ContextExtractor:
    """Extract structured party planning context from chat messages using AI"""
    
    def __init__(self):
        self.ai_service = AIService()
    
    async def extract_context(self, message: str, existing_context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Extract party planning details from a user message.
        Returns a dictionary with theme, budget, location, etc.
        """
        existing_str = json.dumps(existing_context) if existing_context else "{}"
        
        prompt = f"""Extract party planning details from this message and update the existing context.

Message: "{message}"

Existing Context: {existing_str}

Extract and return ONLY a JSON object with these fields (use null for missing values):
{{
    "theme": "party theme or null",
    "budget": number or null,
    "location": "location string or null",
    "num_rooms": number or null,
    "num_tables": number or null,
    "num_guests": number or null,
    "preferences": {{"key": "value"}}
}}

Rules:
- Only update fields mentioned in the message
- Keep existing values if not mentioned
- Extract numbers from text (e.g., "fifty guests" -> 50)
- Infer theme from context (e.g., "space party" -> "space")
- Return valid JSON only, no markdown or explanation
"""
        
        try:
            response = await self.ai_service.generate_text(prompt)
            # Clean up response - remove markdown code blocks if present
            cleaned = response.strip()
            if cleaned.startswith("```json"):
                cleaned = cleaned[7:]
            if cleaned.startswith("```"):
                cleaned = cleaned[3:]
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3]
            cleaned = cleaned.strip()
            
            extracted = json.loads(cleaned)
            
            # Merge with existing context
            if existing_context:
                for key, value in extracted.items():
                    if value is not None:
                        existing_context[key] = value
                return existing_context
            
            return extracted
            
        except Exception as e:
            print(f"Context extraction error: {e}")
            return existing_context or {}
    
    def extract_budget(self, text: str) -> Optional[float]:
        """Extract budget amount from text"""
        # Look for patterns like $5000, 5000 dollars, 5k, etc.
        patterns = [
            r'\$\s*(\d+(?:,\d{3})*(?:\.\d{2})?)',
            r'(\d+(?:,\d{3})*(?:\.\d{2})?)\s*dollars?',
            r'(\d+)k',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                amount_str = match.group(1).replace(',', '')
                amount = float(amount_str)
                if 'k' in text.lower():
                    amount *= 1000
                return amount
        
        return None
    
    def extract_guest_count(self, text: str) -> Optional[int]:
        """Extract number of guests from text"""
        patterns = [
            r'(\d+)\s*guests?',
            r'(\d+)\s*people',
            r'for\s*(\d+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return int(match.group(1))
        
        return None
