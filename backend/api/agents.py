"""
API endpoints for agent execution and monitoring
"""
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
import asyncio

from backend.database import get_db
from backend.db_models import PartyPlanDB, AgentExecutionDB
from backend.agents.orchestrator import AgentOrchestrator
from backend.agents.chat_agent import ChatPlanningAgent
from backend.agents.product_agent import ProductSearchAgent

router = APIRouter()


class AgentExecuteRequest(BaseModel):
    user_input: str
    session_id: Optional[str] = "default"
    budget: Optional[float] = 1000.0
    location: Optional[str] = ""
    num_guests: Optional[int] = None


class AgentExecuteResponse(BaseModel):
    execution_id: int
    party_plan_id: int
    status: str
    message: str


class AgentStatusResponse(BaseModel):
    execution_id: int
    status: str
    current_agent: Optional[str]
    progress: int
    started_at: Optional[str]
    completed_at: Optional[str]
    error: Optional[str]


@router.post("/execute", response_model=AgentExecuteResponse)
async def execute_agent_pipeline(
    request: AgentExecuteRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Start the agent pipeline for party planning.
    Runs asynchronously in the background.
    """
    try:
        # Create party plan record
        party_plan = PartyPlanDB(
            owner_id=1,  # Demo user
            title=f"Party Plan - {request.session_id}",
            description=f"Generated from: {request.user_input[:100]}...",
            budget=request.budget,
            location=request.location,
            num_guests=request.num_guests,
            status="planning"
        )
        db.add(party_plan)
        db.commit()
        db.refresh(party_plan)
        
        # Create execution record
        execution = AgentExecutionDB(
            party_plan_id=party_plan.id,
            status="pending",
            current_agent=None
        )
        db.add(execution)
        db.commit()
        db.refresh(execution)
        
        # Prepare context
        context = {
            "budget": request.budget,
            "location": request.location,
            "num_guests": request.num_guests,
            "party_plan_id": party_plan.id
        }
        
        # Run agents in background
        background_tasks.add_task(
            run_agent_pipeline,
            execution.id,
            party_plan.id,
            request.user_input,
            context
        )
        
        return AgentExecuteResponse(
            execution_id=execution.id,
            party_plan_id=party_plan.id,
            status="started",
            message="Agent pipeline started. Check status for progress."
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/executions", response_model=List[AgentStatusResponse])
async def list_agent_executions(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """List all agent executions"""
    executions = db.query(AgentExecutionDB)\
        .order_by(AgentExecutionDB.started_at.desc())\
        .offset(skip)\
        .limit(limit)\
        .all()
    
    results = []
    for execution in executions:
        # Calculate progress
        progress_map = {
            "pending": 0,
            "running": 50,
            "completed": 100,
            "failed": 0
        }
        progress = progress_map.get(execution.status, 0)
        
        results.append(AgentStatusResponse(
            execution_id=execution.id,
            status=execution.status,
            current_agent=execution.current_agent,
            progress=progress,
            started_at=execution.started_at.isoformat() if execution.started_at else None,
            completed_at=execution.completed_at.isoformat() if execution.completed_at else None,
            error=execution.error_message
        ))
        
    return results


@router.get("/status/{execution_id}", response_model=AgentStatusResponse)
async def get_agent_status(execution_id: int, db: Session = Depends(get_db)):
    """Get current status of agent execution"""
    execution = db.query(AgentExecutionDB).filter(AgentExecutionDB.id == execution_id).first()
    
    if not execution:
        raise HTTPException(status_code=404, detail="Execution not found")
    
    # Calculate progress (simplified)
    progress_map = {
        "pending": 0,
        "running": 50,
        "completed": 100,
        "failed": 0
    }
    progress = progress_map.get(execution.status, 0)
    
    return AgentStatusResponse(
        execution_id=execution.id,
        status=execution.status,
        current_agent=execution.current_agent,
        progress=progress,
        started_at=execution.started_at.isoformat() if execution.started_at else None,
        completed_at=execution.completed_at.isoformat() if execution.completed_at else None,
        error=execution.error_message
    )


@router.get("/results/{execution_id}")
async def get_agent_results(execution_id: int, db: Session = Depends(get_db)):
    """Get final results when execution is complete"""
    execution = db.query(AgentExecutionDB).filter(AgentExecutionDB.id == execution_id).first()
    
    if not execution:
        raise HTTPException(status_code=404, detail="Execution not found")
    
    if execution.status != "completed":
        raise HTTPException(
            status_code=400,
            detail=f"Execution not complete. Current status: {execution.status}"
        )
    
    # Get party plan with all related data
    party_plan = db.query(PartyPlanDB).filter(PartyPlanDB.id == execution.party_plan_id).first()
    
    if not party_plan:
        raise HTTPException(status_code=404, detail="Party plan not found")
    
    return {
        "execution_id": execution.id,
        "party_plan_id": party_plan.id,
        "status": execution.status,
        "plan": {
            "title": party_plan.title,
            "theme": party_plan.theme,
            "budget": party_plan.budget,
            "num_guests": party_plan.num_guests,
            "ai_response": party_plan.ai_response_raw,
            "sections": party_plan.ai_response_sections
        }
    }


async def run_agent_pipeline(execution_id: int, party_plan_id: int, user_input: str, context: Dict[str, Any]):
    """
    Background task to run the agent pipeline.
    This runs asynchronously so the user doesn't have to wait.
    """
    from backend.database import SessionLocal
    from backend.agents.venue_agent import VenueFoodAgent
    from backend.agents.visual_agent import VisualGenerationAgent
    from backend.agents.planning_agent import FinalPlanningAgent
    
    db = SessionLocal()
    
    try:
        # Initialize all 5 agents
        agents = [
            ChatPlanningAgent(),              # Agent 1: Chat & Planning
            ProductSearchAgent(db=db),        # Agent 2: Product Search
            VenueFoodAgent(db=db),            # Agent 3: Venue, Food & Music
            VisualGenerationAgent(db=db),     # Agent 4: AI Visual Generation
            FinalPlanningAgent(db=db)         # Agent 5: Final Planning
        ]
        
        # Create orchestrator
        orchestrator = AgentOrchestrator(agents)
        
        # Execute pipeline
        results = await orchestrator.execute_pipeline(
            user_input=user_input,
            context=context,
            party_plan_id=party_plan_id,
            execution_id=execution_id,
            db=db
        )
        
        # Update party plan with results
        party_plan = db.query(PartyPlanDB).filter(PartyPlanDB.id == party_plan_id).first()
        if party_plan and results.get("agent_results"):
            # Get results from Agent 1
            chat_results = results["agent_results"].get("ChatPlanningAgent", {}).get("data", {})
            party_plan.ai_response_raw = chat_results.get("ai_response_raw")
            party_plan.chat_context = chat_results.get("extracted_context")
            party_plan.theme = chat_results.get("extracted_context", {}).get("theme")
            
            # Get results from Agent 5 (Final Planning)
            final_results = results["agent_results"].get("FinalPlanningAgent", {}).get("data", {})
            if final_results.get("final_plan"):
                party_plan.ai_response_sections = final_results["final_plan"]
            
            db.commit()
        
    except Exception as e:
        print(f"Agent pipeline failed: {str(e)}")
        # Error is already logged in orchestrator
    finally:
        db.close()
