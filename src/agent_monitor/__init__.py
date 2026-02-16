"""
Autonomous Error Monitoring Agent using LangChain.
"""

__version__ = "1.0.0"
__author__ = "AI Agent Systems"
__description__ = "LangChain-based autonomous agent for error monitoring and analysis"

from agent_monitor.agent import AutonomousErrorAgent
from agent_monitor.database import DatabaseManager
from agent_monitor.analyzer import ErrorAnalyzer
from agent_monitor.models import (
    ErrorLog,
    Task,
    TaskStatus,
    TaskPriority,
    ErrorAnalysis,
    ErrorSolution,
    CriticityAssessment,
)

__all__ = [
    "AutonomousErrorAgent",
    "DatabaseManager",
    "ErrorAnalyzer",
    "ErrorLog",
    "Task",
    "TaskStatus",
    "TaskPriority",
    "ErrorAnalysis",
    "ErrorSolution",
    "CriticityAssessment",
]
