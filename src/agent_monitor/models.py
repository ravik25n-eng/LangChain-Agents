"""
Data models for the autonomous error monitoring agent.
"""
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Optional, Dict, Any, List
from enum import Enum
import json


class TaskStatus(str, Enum):
    """Task status enumeration."""
    PENDING = "pending"
    ANALYZING = "analyzing"
    ANALYZED = "analyzed"
    RESOLVED = "resolved"
    FAILED = "failed"
    ACKNOWLEDGED = "acknowledged"


class TaskPriority(str, Enum):
    """Task priority enumeration."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class ErrorLog:
    """Represents an error log from logs_lambda table."""
    
    log_id: int
    timestamp: datetime
    type: str
    function: Optional[str]
    file: Optional[str]
    err_type: Optional[str]
    tags: Optional[Dict[str, Any]]
    lambda_function: Optional[str]
    messages: Optional[str] = None
    stack_trace: Optional[Dict[str, Any]] = None
    extra: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)


@dataclass
class ErrorAnalysis:
    """Represents error analysis results."""
    
    root_cause: str
    analysis_summary: str
    affected_components: List[str]
    error_pattern: str
    technical_details: Dict[str, Any]
    
    def to_json(self) -> str:
        """Convert to JSON."""
        return json.dumps(asdict(self))
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)


@dataclass
class ErrorSolution:
    """Represents error solution."""
    
    immediate_action: str
    long_term_fix: str
    prevention_strategy: str
    estimated_effort: str  # e.g., "low", "medium", "high"
    actions_to_take: List[str]
    confidence_score: float  # 0.0 to 1.0
    
    def to_json(self) -> str:
        """Convert to JSON."""
        return json.dumps(asdict(self))
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)


@dataclass
class CriticityAssessment:
    """Represents criticality assessment."""
    
    severity_level: str  # critical, high, medium, low
    impact_score: float  # 0.0 to 1.0
    urgency: str  # immediate, soon, deferred
    affected_users: Optional[str]
    business_impact: str
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)


@dataclass
class Task:
    """Represents a task in the tasks table."""
    
    log_id: int
    analysis: Dict[str, Any]
    solution: Dict[str, Any]
    status: str = TaskStatus.PENDING.value
    priority: str = TaskPriority.MEDIUM.value
    created_by_agent: str = "ai_agent"
    model_used: Optional[str] = None
    confidence_score: Optional[float] = None
    task_id: Optional[int] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for database insertion."""
        data = asdict(self)
        # Remove None values except for optional fields
        return {k: v for k, v in data.items() if v is not None or k in ['task_id', 'created_at', 'updated_at']}


@dataclass
class DuplicateCheckResult:
    """Result of duplicate check."""
    
    is_duplicate: bool
    similar_task_id: Optional[int] = None
    similarity_score: Optional[float] = None
    existing_analysis: Optional[Dict[str, Any]] = None
