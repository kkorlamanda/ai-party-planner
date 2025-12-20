from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from backend.models import ChatMessage, ChatSession, PartyRequest, PartyPlanCreate
from backend.services.ai_service import AIService
from backend.services.context_extractor import ContextExtractor
from backend.services.response_parser import ResponseParser
from backend.database import get_db
from backend.db_models import PartyPlanDB, UserDB
from pydantic import BaseModel
from typing import List, Dict, Any, Optional

router = APIRouter()
ai_service = AIService()
context_extractor = ContextExtractor()
response_parser = ResponseParser()

# In-memory storage for demo (replace with DB in production)
chat_sessions = {}
party_contexts = {}
plan_ids = {}  # Track which plan_id belongs to which session

class MessageRequest(BaseModel):
    content: str
    session_id: Optional[str] = "default"

class MessageResponse(BaseModel):
    role: str
    content: str
    context: Optional[Dict[str, Any]] = None
    parsed_sections: Optional[Dict[str, Any]] = None
    plan_id: Optional[int] = None  # NEW: Include generated plan ID

@router.post("/message", response_model=MessageResponse)
async def send_message(request: MessageRequest, db: Session = Depends(get_db)):
    """
    Send a chat message and get AI response.
    Automatically extracts party planning context and saves to database.
    """
    session_id = request.session_id
    
    # Initialize session if needed
    if session_id not in chat_sessions:
        chat_sessions[session_id] = []
        party_contexts[session_id] = {}
    
    # Save user message
    user_msg = ChatMessage(role="user", content=request.content)
    chat_sessions[session_id].append(user_msg)
    
    # Extract context from message
    existing_context = party_contexts.get(session_id, {})
    updated_context = await context_extractor.extract_context(
        request.content,
        existing_context
    )
    party_contexts[session_id] = updated_context
    
    # Generate AI response with context
    context_str = f"\nCurrent party context: {updated_context}" if updated_context else ""
    prompt = f"{request.content}{context_str}"
    response_text = await ai_service.generate_text(prompt)
    
    # Parse response into sections
    parsed_sections = response_parser.parse_response(response_text)
    
    # Save assistant message
    assistant_msg = ChatMessage(role="assistant", content=response_text)
    chat_sessions[session_id].append(assistant_msg)
    
    # AUTO-SAVE: Create or update party plan in database with smart deduplication
    plan_id = None
    if updated_context and updated_context.get('theme'):  # Only save if meaningful context exists
        try:
            # For demo, use a default user (ID 1)
            default_user = db.query(UserDB).first()
            if default_user:
                # Check if session already has a plan
                if session_id in plan_ids:
                    # Update existing plan
                    existing_plan = db.query(PartyPlanDB).filter(PartyPlanDB.id == plan_ids[session_id]).first()
                    if existing_plan:
                        existing_plan.chat_context = updated_context
                        existing_plan.ai_response_raw = response_text
                        existing_plan.ai_response_sections = parsed_sections
                        if updated_context.get('theme'):
                            existing_plan.theme = updated_context['theme']
                        if updated_context.get('num_guests'):
                            existing_plan.num_guests = updated_context['num_guests']
                        if updated_context.get('budget'):
                            existing_plan.budget = updated_context['budget']
                        db.commit()
                        plan_id = existing_plan.id
                else:
                    # SMART DEDUPLICATION: Check for similar existing plans
                    theme = updated_context.get('theme', '').lower()
                    num_guests = updated_context.get('num_guests')
                    budget = updated_context.get('budget', 1000.0)
                    
                    # Find similar plans (same theme, similar guest count and budget)
                    similar_plans = db.query(PartyPlanDB).filter(
                        PartyPlanDB.owner_id == default_user.id,
                        PartyPlanDB.theme.ilike(f"%{theme}%")
                    ).all()
                    
                    is_duplicate = False
                    for similar in similar_plans:
                        # Consider duplicate if theme matches and guests/budget are within 20%
                        if similar.num_guests and num_guests:
                            guest_diff = abs(similar.num_guests - num_guests) / max(similar.num_guests, num_guests)
                            if guest_diff < 0.2:  # Within 20%
                                budget_diff = abs(similar.budget - budget) / max(similar.budget, budget)
                                if budget_diff < 0.2:  # Within 20%
                                    is_duplicate = True
                                    plan_id = similar.id
                                    plan_ids[session_id] = plan_id
                                    # Update the existing plan instead
                                    similar.chat_context = updated_context
                                    similar.ai_response_raw = response_text
                                    similar.ai_response_sections = parsed_sections
                                    db.commit()
                                    break
                    
                    # Create new plan only if not a duplicate
                    if not is_duplicate:
                        new_plan = PartyPlanDB(
                            owner_id=default_user.id,
                            title=f"{updated_context.get('theme', 'Untitled')} Party",
                            description=f"Auto-saved from chat session {session_id}",
                            theme=updated_context.get('theme'),
                            num_guests=updated_context.get('num_guests'),
                            budget=updated_context.get('budget', 1000.0),
                            location=updated_context.get('location'),
                            chat_context=updated_context,
                            ai_response_raw=response_text,
                            ai_response_sections=parsed_sections,
                            is_public=True,  # Auto-publish unique plans to Explore
                        )
                        db.add(new_plan)
                        db.commit()
                        db.refresh(new_plan)
                        plan_id = new_plan.id
                        plan_ids[session_id] = plan_id
        except Exception as e:
            print(f"Error auto-saving party plan: {e}")
    
    return MessageResponse(
        role="assistant",
        content=response_text,
        context=updated_context,
        parsed_sections=parsed_sections,
        plan_id=plan_id
    )

@router.get("/history/{session_id}", response_model=List[ChatMessage])
async def get_history(session_id: str):
    """Get chat history for a session"""
    return chat_sessions.get(session_id, [])

@router.get("/context/{session_id}", response_model=PartyRequest)
async def get_context(session_id: str):
    """Get extracted party planning context for a session"""
    context = party_contexts.get(session_id, {})
    return PartyRequest(**context)

@router.post("/context/{session_id}", response_model=PartyRequest)
async def update_context(session_id: str, context: PartyRequest):
    """Manually update party planning context"""
    party_contexts[session_id] = context.dict()
    return context

@router.delete("/session/{session_id}")
async def clear_session(session_id: str):
    """Clear chat session and context"""
    if session_id in chat_sessions:
        del chat_sessions[session_id]
    if session_id in party_contexts:
        del party_contexts[session_id]
    return {"message": "Session cleared"}
