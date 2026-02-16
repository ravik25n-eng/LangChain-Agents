"""
Error analyzer module using LangChain and LLM.
"""
import logging
import json
from typing import Dict, Any, Optional
from langchain.llms import Ollama
from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate

from agent_monitor.config import AppConfig
from agent_monitor.models import (
    ErrorLog,
    ErrorAnalysis,
    ErrorSolution,
    CriticityAssessment,
    TaskPriority,
)

logger = logging.getLogger(__name__)


class ErrorAnalyzer:
    """Analyzes error logs using LLM."""
    
    def __init__(self):
        """Initialize the error analyzer."""
        self.llm = Ollama(
            base_url=AppConfig.LLM.BASE_URL,
            model=AppConfig.LLM.MODEL_NAME,
            temperature=AppConfig.LLM.TEMPERATURE,
            top_p=0.9,
        )
        logger.info(f"ErrorAnalyzer initialized with model: {AppConfig.LLM.MODEL_NAME}")
    
    def analyze_error(self, error_log: ErrorLog) -> Optional[Dict[str, Any]]:
        """
        Analyze an error log and generate analysis, solution, and criticality.
        
        Args:
            error_log: The error log to analyze
            
        Returns:
            Dictionary containing analysis, solution, and criticality, or None on failure
        """
        try:
            # Prepare error context
            error_context = self._prepare_error_context(error_log)
            
            # Perform analysis
            analysis = self._analyze_error_cause(error_context)
            if not analysis:
                return None
            
            # Generate solution
            solution = self._generate_solution(error_context, analysis)
            if not solution:
                return None
            
            # Assess criticality
            criticality = self._assess_criticality(error_context, analysis)
            if not criticality:
                return None
            
            # Determine priority
            priority = self._determine_priority(criticality)
            
            result = {
                "analysis": analysis,
                "solution": solution,
                "criticality": criticality,
                "priority": priority,
            }
            
            logger.info(
                f"Error analysis completed: log_id={error_log.log_id}, "
                f"priority={priority}"
            )
            return result
            
        except Exception as e:
            logger.error(f"Error during error analysis: {e}")
            return None
    
    def _prepare_error_context(self, error_log: ErrorLog) -> str:
        """Prepare context string for LLM analysis."""
        context = f"""
ERROR LOG DETAILS:
- Log ID: {error_log.log_id}
- Timestamp: {error_log.timestamp}
- Error Type: {error_log.err_type}
- Function: {error_log.function}
- File: {error_log.file}
- Lambda Function: {error_log.lambda_function}
- Messages: {error_log.messages}
- Stack Trace: {json.dumps(error_log.stack_trace, indent=2) if error_log.stack_trace else 'N/A'}
- Tags: {json.dumps(error_log.tags, indent=2) if error_log.tags else 'N/A'}
- Extra Info: {json.dumps(error_log.extra, indent=2) if error_log.extra else 'N/A'}
"""
        return context
    
    def _analyze_error_cause(self, error_context: str) -> Optional[Dict[str, Any]]:
        """Analyze the root cause of the error."""
        prompt_template = PromptTemplate(
            input_variables=["error_context"],
            template="""Analyze the following error log and provide a detailed root cause analysis:

{error_context}

Please provide your analysis in the following JSON format:
{{
  "root_cause": "The main root cause of the error",
  "analysis_summary": "Brief summary of what went wrong",
  "affected_components": ["component1", "component2"],
  "error_pattern": "Is this a known pattern or recurring issue?",
  "technical_details": {{
    "likely_cause": "Technical explanation",
    "triggering_condition": "What condition triggered this error",
    "related_issues": "Any related issues to watch for"
  }}
}}

Respond with ONLY valid JSON, no additional text."""
        )
        
        try:
            chain = LLMChain(llm=self.llm, prompt=prompt_template)
            response = chain.run(error_context=error_context)
            
            # Extract JSON from response
            analysis_dict = self._extract_json(response)
            if not analysis_dict:
                logger.warning("Could not extract valid JSON from analysis response")
                return None
            
            return analysis_dict
            
        except Exception as e:
            logger.error(f"Error during root cause analysis: {e}")
            return None
    
    def _generate_solution(
        self, 
        error_context: str, 
        analysis: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """Generate a solution for the error."""
        prompt_template = PromptTemplate(
            input_variables=["error_context", "analysis"],
            template="""Based on this error analysis:

{analysis}

For this error:
{error_context}

Provide a detailed solution plan in the following JSON format:
{{
  "immediate_action": "What to do right now to prevent further issues",
  "long_term_fix": "What to fix in the code/infrastructure",
  "prevention_strategy": "How to prevent this from happening again",
  "estimated_effort": "low/medium/high",
  "actions_to_take": [
    "Step 1 to fix the issue",
    "Step 2 to fix the issue"
  ],
  "confidence_score": 0.85
}}

Respond with ONLY valid JSON, no additional text."""
        )
        
        try:
            chain = LLMChain(llm=self.llm, prompt=prompt_template)
            response = chain.run(
                error_context=error_context,
                analysis=json.dumps(analysis, indent=2)
            )
            
            solution_dict = self._extract_json(response)
            if not solution_dict:
                logger.warning("Could not extract valid JSON from solution response")
                return None
            
            # Normalize confidence score
            if "confidence_score" in solution_dict:
                solution_dict["confidence_score"] = float(
                    solution_dict.get("confidence_score", 0.5)
                )
            
            return solution_dict
            
        except Exception as e:
            logger.error(f"Error during solution generation: {e}")
            return None
    
    def _assess_criticality(
        self, 
        error_context: str, 
        analysis: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """Assess the criticality of the error."""
        prompt_template = PromptTemplate(
            input_variables=["error_context", "analysis"],
            template="""Based on this error analysis:

{analysis}

For this error:
{error_context}

Assess the criticality in the following JSON format:
{{
  "severity_level": "critical/high/medium/low",
  "impact_score": 0.85,
  "urgency": "immediate/soon/deferred",
  "affected_users": "How many users might be affected?",
  "business_impact": "What is the business impact of this error?"
}}

Respond with ONLY valid JSON, no additional text."""
        )
        
        try:
            chain = LLMChain(llm=self.llm, prompt=prompt_template)
            response = chain.run(
                error_context=error_context,
                analysis=json.dumps(analysis, indent=2)
            )
            
            criticality_dict = self._extract_json(response)
            if not criticality_dict:
                logger.warning("Could not extract valid JSON from criticality response")
                return None
            
            # Normalize impact score
            if "impact_score" in criticality_dict:
                criticality_dict["impact_score"] = float(
                    criticality_dict.get("impact_score", 0.5)
                )
            
            return criticality_dict
            
        except Exception as e:
            logger.error(f"Error during criticality assessment: {e}")
            return None
    
    def _determine_priority(self, criticality: Dict[str, Any]) -> str:
        """Determine task priority based on criticality assessment."""
        severity_level = criticality.get("severity_level", "medium").lower()
        impact_score = criticality.get("impact_score", 0.5)
        
        if severity_level == "critical" or impact_score >= 0.8:
            return TaskPriority.CRITICAL.value
        elif severity_level == "high" or impact_score >= 0.6:
            return TaskPriority.HIGH.value
        elif severity_level == "medium" or impact_score >= 0.3:
            return TaskPriority.MEDIUM.value
        else:
            return TaskPriority.LOW.value
    
    @staticmethod
    def _extract_json(text: str) -> Optional[Dict[str, Any]]:
        """Extract JSON from LLM response."""
        try:
            # Try to parse as-is first
            try:
                return json.loads(text)
            except json.JSONDecodeError:
                pass
            
            # Try to find JSON block in the text
            import re
            json_match = re.search(r'\{.*\}', text, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                return json.loads(json_str)
            
            logger.warning(f"Could not extract JSON from response: {text[:200]}")
            return None
            
        except Exception as e:
            logger.error(f"Error extracting JSON: {e}")
            return None
