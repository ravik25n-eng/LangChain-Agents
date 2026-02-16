"""
Main autonomous error monitoring agent using LangChain.
"""
import logging
import time
from datetime import datetime
from typing import List, Optional

from agent_monitor.config import AppConfig
from agent_monitor.database import DatabaseManager
from agent_monitor.models import ErrorLog, Task, TaskStatus, DuplicateCheckResult
from agent_monitor.analyzer import ErrorAnalyzer

logger = logging.getLogger(__name__)


class AutonomousErrorAgent:
    """
    Autonomous agent that monitors logs, analyzes errors, and creates tasks.
    Runs continuously without human intervention.
    """
    
    def __init__(self):
        """Initialize the autonomous agent."""
        self.db_manager = DatabaseManager()
        self.analyzer = ErrorAnalyzer()
        self.total_errors_processed = 0
        self.total_tasks_created = 0
        self.total_duplicates_found = 0
        self.first_run = True  # Track if this is the first monitoring cycle
        
        logger.info("AutonomousErrorAgent initialized")
    
    def start(self) -> None:
        """Start the agent in continuous monitoring mode."""
        logger.info("Starting autonomous error monitoring agent...")
        logger.info(f"Poll interval: {AppConfig.AGENT.POLL_INTERVAL} seconds")
        logger.info(f"Batch size: {AppConfig.AGENT.BATCH_SIZE}")
        
        # Test database connection
        if not self.db_manager.test_connection():
            logger.error("Failed to connect to database. Exiting.")
            return
        
        # Main loop
        iteration = 0
        try:
            while True:
                iteration += 1
                self._run_monitoring_cycle(iteration)
                
                # Wait before next cycle
                time.sleep(AppConfig.AGENT.POLL_INTERVAL)
                
        except KeyboardInterrupt:
            logger.info("Agent interrupted by user")
        except Exception as e:
            logger.error(f"Unexpected error in agent loop: {e}")
        finally:
            self.shutdown()
    
    def _run_monitoring_cycle(self, iteration: int) -> None:
        """Run a single monitoring cycle."""
        start_time = datetime.now()
        logger.info(f"[Iteration {iteration}] Starting monitoring cycle at {start_time}")
        
        try:
            # Step 1: Fetch new errors
            # On first run, fetch initial batch size to catch up with existing errors
            batch_size = AppConfig.AGENT.INITIAL_BATCH_SIZE if self.first_run else AppConfig.AGENT.BATCH_SIZE
            
            if self.first_run:
                logger.info(f"First run detected - fetching up to {batch_size} errors to catch up")
                self.first_run = False
            
            error_logs = self.db_manager.fetch_new_errors(
                batch_size=batch_size
            )
            
            if not error_logs:
                logger.debug("No new errors found")
                return
            
            logger.info(f"Found {len(error_logs)} new errors to process")
            
            # Step 2: Process each error
            for idx, error_log in enumerate(error_logs, 1):
                logger.info(
                    f"Processing error {idx}/{len(error_logs)}: "
                    f"log_id={error_log.log_id}, type={error_log.err_type}"
                )
                self._process_error(error_log)
            
            # Step 3: Log stats
            elapsed = (datetime.now() - start_time).total_seconds()
            stats = self.db_manager.get_task_stats()
            logger.info(
                f"[Iteration {iteration}] Cycle completed in {elapsed:.2f}s. "
                f"Processed: {len(error_logs)} errors. "
                f"Task Stats: {stats}"
            )
            
        except Exception as e:
            logger.error(f"Error during monitoring cycle: {e}")
    
    def _process_error(self, error_log: ErrorLog) -> None:
        """
        Process a single error log:
        1. Check for duplicates
        2. If new, analyze and create task
        3. Handle duplicates
        """
        try:
            # Step 1: Check for duplicates
            duplicate_check = self.db_manager.check_duplicate_error(error_log)
            
            if duplicate_check.is_duplicate:
                logger.info(
                    f"Error is duplicate of task {duplicate_check.similar_task_id}. "
                    f"Similarity: {duplicate_check.similarity_score}"
                )
                self.total_duplicates_found += 1
                return
            
            # Step 2: Analyze Error
            logger.debug(f"Analyzing error: log_id={error_log.log_id}")
            analysis_result = self.analyzer.analyze_error(error_log)
            
            if not analysis_result:
                logger.error(f"Failed to analyze error: log_id={error_log.log_id}")
                return
            
            # Step 3: Create Task
            task = Task(
                log_id=error_log.log_id,
                analysis=analysis_result["analysis"],
                solution=analysis_result["solution"],
                status=TaskStatus.ANALYZED.value,
                priority=analysis_result["priority"],
                model_used=AppConfig.LLM.MODEL_NAME,
                confidence_score=analysis_result["solution"].get("confidence_score", 0.5)
            )
            
            task_id = self.db_manager.create_task(task)
            if task_id:
                self.total_tasks_created += 1
                logger.info(
                    f"Task created successfully: task_id={task_id}, "
                    f"priority={task.priority}. "
                    f"Error: {error_log.err_type} in {error_log.function}"
                )
                
                # Log the full analysis for reference
                self._log_analysis_details(task_id, analysis_result)
            else:
                logger.error(f"Failed to create task for error: log_id={error_log.log_id}")
            
            self.total_errors_processed += 1
            
        except Exception as e:
            logger.error(f"Error processing error log: {e}")
    
    def _log_analysis_details(
        self, 
        task_id: int, 
        analysis_result: dict
    ) -> None:
        """Log detailed analysis for reference."""
        try:
            logger.debug(
                f"Task {task_id} Root Cause: "
                f"{analysis_result['analysis'].get('root_cause', 'N/A')}"
            )
            logger.debug(
                f"Task {task_id} Solution: "
                f"{analysis_result['solution'].get('immediate_action', 'N/A')}"
            )
            logger.debug(
                f"Task {task_id} Severity: "
                f"{analysis_result['criticality'].get('severity_level', 'N/A')}"
            )
        except Exception as e:
            logger.error(f"Error logging analysis details: {e}")
    
    def shutdown(self) -> None:
        """Shutdown the agent and cleanup resources."""
        logger.info("Shutting down agent...")
        logger.info(
            f"Session Statistics: "
            f"Errors Processed={self.total_errors_processed}, "
            f"Tasks Created={self.total_tasks_created}, "
            f"Duplicates Found={self.total_duplicates_found}"
        )
        
        # Close database connections
        self.db_manager.close_all()
        logger.info("Agent shutdown completed")
    
    def run_single_cycle(self) -> int:
        """
        Run a single monitoring cycle (useful for testing).
        
        Returns:
            Number of tasks created in this cycle
        """
        iterations_before = self.total_tasks_created
        self._run_monitoring_cycle(1)
        return self.total_tasks_created - iterations_before
    
    def get_statistics(self) -> dict:
        """Get current agent statistics."""
        return {
            "total_errors_processed": self.total_errors_processed,
            "total_tasks_created": self.total_tasks_created,
            "total_duplicates_found": self.total_duplicates_found,
            "task_statistics": self.db_manager.get_task_stats(),
        }
