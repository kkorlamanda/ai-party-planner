"""
Agent Orchestrator
Manages the execution of the agent pipeline.
"""
from typing import Dict, Any, List, Optional
from datetime import datetime
import asyncio
import logging
from sqlalchemy.orm import Session

from backend.agents.base_agent import BaseAgent, AgentResult, AgentStatus
from backend.db_models import AgentExecutionDB, PartyPlanDB
from backend.database import SessionLocal

logger = logging.getLogger(__name__)


class AgentOrchestrator:
    """
    Orchestrates the execution of multiple agents in sequence.
    Manages state, error handling, and progress tracking.
    """
    
    def __init__(self, agents: List[BaseAgent]):
        self.agents = agents
        self.logger = logging.getLogger("orchestrator")
    
    async def execute_pipeline(
        self,
        user_input: str,
        context: Dict[str, Any],
        party_plan_id: int,
        execution_id: int,
        db: Session
    ) -> Dict[str, Any]:
        """
        Execute the full agent pipeline.
        
        Args:
            user_input: Initial user request
            context: User preferences, budget, location, etc.
            party_plan_id: ID of the party plan being processed
            execution_id: ID of the execution record
            db: Database session
        
        Returns:
            Dictionary with final results from all agents
        """
        self.logger.info(f"Starting agent pipeline for plan {party_plan_id}")
        
        # Get execution record
        execution = db.query(AgentExecutionDB).filter(AgentExecutionDB.id == execution_id).first()
        if not execution:
            raise ValueError(f"Execution {execution_id} not found")
            
        execution.status = AgentStatus.RUNNING
        execution.current_agent = self.agents[0].name if self.agents else None
        execution.started_at = datetime.utcnow()
        
        db.commit()
        db.refresh(execution)
        
        # Initialize pipeline state
        pipeline_state = {
            "user_input": user_input,
            "context": context,
            "agent_results": {},
            "execution_id": execution.id
        }
        
        current_input = {"user_input": user_input}
        
        try:
            # Execute agents sequentially
            for i, agent in enumerate(self.agents):
                self.logger.info(f"Executing agent {i+1}/{len(self.agents)}: {agent.name}")
                
                # Update execution status
                execution.current_agent = agent.name
                db.commit()
                
                # Run agent
                result = await agent.run(current_input, context)
                
                # Store result
                pipeline_state["agent_results"][agent.name] = result.to_dict()
                
                # Check if agent failed
                if result.status == AgentStatus.FAILED:
                    self.logger.error(f"Agent {agent.name} failed: {result.error}")
                    execution.status = AgentStatus.FAILED
                    execution.error_message = result.error
                    execution.completed_at = datetime.utcnow()
                    db.commit()
                    raise Exception(f"Agent {agent.name} failed: {result.error}")
                
                # Pass output to next agent
                current_input = result.data
            
            # All agents completed successfully
            execution.status = AgentStatus.COMPLETED
            execution.completed_at = datetime.utcnow()
            db.commit()
            
            self.logger.info("Agent pipeline completed successfully")
            return pipeline_state
            
        except Exception as e:
            self.logger.error(f"Pipeline failed: {str(e)}", exc_info=True)
            execution.status = AgentStatus.FAILED
            execution.error_message = str(e)
            execution.completed_at = datetime.utcnow()
            db.commit()
            raise
    
    async def get_execution_status(self, execution_id: int, db: Session) -> Dict[str, Any]:
        """Get current status of an agent execution"""
        execution = db.query(AgentExecutionDB).filter(AgentExecutionDB.id == execution_id).first()
        
        if not execution:
            raise ValueError(f"Execution {execution_id} not found")
        
        # Calculate progress
        if execution.status == AgentStatus.COMPLETED:
            progress = 100
        elif execution.status == AgentStatus.FAILED:
            progress = 0
        else:
            # Estimate based on current agent
            agent_names = [a.name for a in self.agents]
            if execution.current_agent in agent_names:
                current_index = agent_names.index(execution.current_agent)
                progress = int((current_index / len(agent_names)) * 100)
            else:
                progress = 0
        
        return {
            "execution_id": execution.id,
            "status": execution.status,
            "current_agent": execution.current_agent,
            "progress": progress,
            "started_at": execution.started_at.isoformat() if execution.started_at else None,
            "completed_at": execution.completed_at.isoformat() if execution.completed_at else None,
            "error": execution.error_message
        }
