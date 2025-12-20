import json
import re
from typing import Dict, List, Any

class ResponseParser:
    """Parse AI responses into categorized sections for beautiful presentation"""
    
    def parse_response(self, ai_response: str) -> Dict[str, Any]:
        """
        Parse AI response into structured sections.
        Returns a dictionary with categorized content.
        """
        sections = {
            "timeline": [],
            "budget_breakdown": [],
            "venue": [],
            "decorations": [],
            "food_beverages": [],
            "entertainment": [],
            "vendors": [],
            "other": []
        }
        
        # Split response into lines
        lines = ai_response.split('\n')
        current_section = "other"
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Detect section headers
            lower_line = line.lower()
            if any(word in lower_line for word in ['timeline', 'schedule', 'timing']):
                current_section = "timeline"
            elif any(word in lower_line for word in ['budget', 'cost', 'price', 'expense']):
                current_section = "budget_breakdown"
            elif any(word in lower_line for word in ['venue', 'location', 'place']):
                current_section = "venue"
            elif any(word in lower_line for word in ['decoration', 'decor', 'theme']):
                current_section = "decorations"
            elif any(word in lower_line for word in ['food', 'beverage', 'catering', 'menu']):
                current_section = "food_beverages"
            elif any(word in lower_line for word in ['entertainment', 'music', 'dj', 'band']):
                current_section = "entertainment"
            elif any(word in lower_line for word in ['vendor', 'supplier', 'service']):
                current_section = "vendors"
            else:
                # Add content to current section
                if line and not line.startswith('#'):
                    sections[current_section].append(line)
        
        # Remove empty sections
        sections = {k: v for k, v in sections.items() if v}
        
        return sections
    
    def extract_budget_items(self, text: str) -> List[Dict[str, Any]]:
        """Extract budget line items from text"""
        items = []
        
        # Look for patterns like "Item: $500" or "- Item $500"
        pattern = r'[-•]\s*([^:$]+)[:]\s*\$?\s*(\d+(?:,\d{3})*(?:\.\d{2})?)'
        matches = re.findall(pattern, text)
        
        for item_name, amount in matches:
            items.append({
                "name": item_name.strip(),
                "amount": float(amount.replace(',', ''))
            })
        
        return items
    
    def extract_timeline_events(self, text: str) -> List[Dict[str, str]]:
        """Extract timeline events from text"""
        events = []
        
        # Look for time patterns
        lines = text.split('\n')
        for line in lines:
            # Match patterns like "3:00 PM - Activity" or "15:00 - Activity"
            time_match = re.search(r'(\d{1,2}:\d{2}\s*(?:AM|PM)?)\s*[-:]\s*(.+)', line, re.IGNORECASE)
            if time_match:
                events.append({
                    "time": time_match.group(1),
                    "activity": time_match.group(2).strip()
                })
        
        return events
    
    def categorize_content(self, content: str) -> str:
        """Determine the category of a piece of content"""
        lower_content = content.lower()
        
        if any(word in lower_content for word in ['time', 'schedule', 'clock', 'hour']):
            return "timeline"
        elif any(word in lower_content for word in ['$', 'cost', 'price', 'budget']):
            return "budget_breakdown"
        elif any(word in lower_content for word in ['venue', 'hall', 'location']):
            return "venue"
        elif any(word in lower_content for word in ['decoration', 'balloon', 'flower']):
            return "decorations"
        elif any(word in lower_content for word in ['food', 'cake', 'drink', 'catering']):
            return "food_beverages"
        elif any(word in lower_content for word in ['music', 'dj', 'band', 'entertainment']):
            return "entertainment"
        elif any(word in lower_content for word in ['vendor', 'supplier', 'contact']):
            return "vendors"
        else:
            return "other"
