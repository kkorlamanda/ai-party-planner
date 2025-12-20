"""
Base Agent Class
All agents inherit from this class for common functionality.
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class AgentStatus:
    """Agent execution status constants"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    PARTIAL = "partial"


class AgentResult:
    """Standardized agent result format"""
    def __init__(
        self,
        status: str,
        data: Dict[str, Any],
        error: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ):
        self.status = status
        self.data = data
        self.error = error
        self.metadata = metadata or {}
        self.timestamp = datetime.utcnow()
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "status": self.status,
            "data": self.data,
            "error": self.error,
            "metadata": self.metadata,
            "timestamp": self.timestamp.isoformat()
        }


class BaseAgent(ABC):
    """
    Base class for all agents in the party planning pipeline.
    Provides common functionality for state management, logging, and error handling.
    """
    
    def __init__(self, name: str):
        self.name = name
        self.logger = logging.getLogger(f"agent.{name}")
    
    @abstractmethod
    async def execute(self, input_data: Dict[str, Any], context: Dict[str, Any]) -> AgentResult:
        """
        Execute the agent's main logic.
        
        Args:
            input_data: Data from previous agent or user input
            context: Shared context (user preferences, budget, etc.)
        
        Returns:
            AgentResult with status and output data
        """
        pass
    
    async def run(self, input_data: Dict[str, Any], context: Dict[str, Any]) -> AgentResult:
        """
        Wrapper around execute with error handling and logging.
        """
        self.logger.info(f"Starting agent: {self.name}")
        
        try:
            # Validate input
            self._validate_input(input_data, context)
            
            # Execute agent logic
            result = await self.execute(input_data, context)
            
            self.logger.info(f"Agent {self.name} completed with status: {result.status}")
            return result
            
        except Exception as e:
            self.logger.error(f"Agent {self.name} failed: {str(e)}", exc_info=True)
            return AgentResult(
                status=AgentStatus.FAILED,
                data={},
                error=str(e),
                metadata={"agent": self.name}
            )
    
    def _validate_input(self, input_data: Dict[str, Any], context: Dict[str, Any]):
        """
        Validate input data. Override in subclasses for specific validation.
        """
        if not isinstance(input_data, dict):
            raise ValueError("input_data must be a dictionary")
        if not isinstance(context, dict):
            raise ValueError("context must be a dictionary")
    
    def _log_progress(self, message: str, progress: int = None):
        """Log progress with optional percentage"""
        log_msg = f"[{self.name}] {message}"
        if progress is not None:
            log_msg += f" ({progress}%)"
        self.logger.info(log_msg)
