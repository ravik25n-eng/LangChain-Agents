"""
Database helper module for PostgreSQL operations.
"""
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Tuple
import psycopg2
from psycopg2.extras import RealDictCursor
from psycopg2.pool import SimpleConnectionPool

from agent_monitor.config import AppConfig, DatabaseConfig
from agent_monitor.models import ErrorLog, Task, DuplicateCheckResult

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Manages database connections and operations."""
    
    _pool: Optional[SimpleConnectionPool] = None
    
    def __init__(self, min_connections: int = 1, max_connections: int = 5):
        """Initialize database manager with connection pool."""
        if DatabaseManager._pool is None:
            try:
                DatabaseManager._pool = SimpleConnectionPool(
                    min_connections,
                    max_connections,
                    DatabaseConfig.get_connection_string()
                )
                logger.info("Database connection pool created successfully")
            except Exception as e:
                logger.error(f"Failed to create database connection pool: {e}")
                raise
    
    @classmethod
    def get_connection(cls):
        """Get a connection from the pool."""
        if cls._pool is None:
            raise RuntimeError("Database pool not initialized")
        return cls._pool.getconn()
    
    @classmethod
    def return_connection(cls, conn):
        """Return a connection to the pool."""
        if cls._pool is not None:
            cls._pool.putconn(conn)
    
    @classmethod
    def close_all(cls):
        """Close all connections in the pool."""
        if cls._pool is not None:
            cls._pool.closeall()
            cls._pool = None
            logger.info("All database connections closed")
    
    def fetch_new_errors(
        self, 
        batch_size: int = 10,
        hours_back: int = 24
    ) -> List[ErrorLog]:
        """
        Fetch new error logs that haven't been processed.
        
        Args:
            batch_size: Maximum number of errors to fetch
            hours_back: Look back this many hours for errors
            
        Returns:
            List of ErrorLog objects
        """
        conn = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            # Query to fetch errors with details
            query = """
                SELECT 
                    ll.log_id,
                    ll.timestamp,
                    ll.type,
                    ll.function,
                    ll.file,
                    ll.err_type,
                    ll.tags,
                    ll.lambda_function,
                    lld.messages,
                    lld.stack_trace,
                    lld.extra
                FROM public.logs_lambda ll
                LEFT JOIN public.logs_lambda_details lld 
                    ON ll.log_id = lld.log_id
                WHERE 
                    ll.type = 'ERROR'
                    AND ll.timestamp > NOW() - INTERVAL '%s hours'
                    AND NOT EXISTS (
                        SELECT 1 FROM public.tasks t 
                        WHERE t.log_id = ll.log_id
                    )
                ORDER BY ll.timestamp DESC
                LIMIT %s
            """
            
            cursor.execute(query, (hours_back, batch_size))
            rows = cursor.fetchall()
            
            errors = []
            for row in rows:
                error_log = ErrorLog(
                    log_id=row['log_id'],
                    timestamp=row['timestamp'],
                    type=row['type'],
                    function=row['function'],
                    file=row['file'],
                    err_type=row['err_type'],
                    tags=row['tags'],
                    lambda_function=row['lambda_function'],
                    messages=row['messages'],
                    stack_trace=row['stack_trace'],
                    extra=row['extra']
                )
                errors.append(error_log)
            
            logger.info(f"Fetched {len(errors)} new error logs")
            return errors
            
        except Exception as e:
            logger.error(f"Error fetching new errors: {e}")
            raise
        finally:
            if conn:
                self.return_connection(conn)
    
    def check_duplicate_error(
        self, 
        error_log: ErrorLog
    ) -> DuplicateCheckResult:
        """
        Check if a similar error has already been analyzed.
        
        Args:
            error_log: The error log to check
            
        Returns:
            DuplicateCheckResult with duplicate status and details
        """
        conn = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            # Look for similar errors by err_type and function
            query = """
                SELECT 
                    t.task_id,
                    t.analysis,
                    ll.err_type,
                    ll.function,
                    ll.timestamp
                FROM public.tasks t
                JOIN public.logs_lambda ll ON t.log_id = ll.log_id
                WHERE 
                    ll.err_type = %s
                    AND ll.function = %s
                    AND ll.timestamp > NOW() - INTERVAL '7 days'
                ORDER BY ll.timestamp DESC
                LIMIT 5
            """
            
            cursor.execute(
                query, 
                (error_log.err_type, error_log.function)
            )
            similar_tasks = cursor.fetchall()
            
            if similar_tasks:
                # Return the most recent similar task
                most_recent = similar_tasks[0]
                logger.info(
                    f"Found similar error: task_id={most_recent['task_id']}, "
                    f"err_type={error_log.err_type}"
                )
                return DuplicateCheckResult(
                    is_duplicate=True,
                    similar_task_id=most_recent['task_id'],
                    similarity_score=0.95,  # High confidence match
                    existing_analysis=most_recent['analysis']
                )
            
            return DuplicateCheckResult(is_duplicate=False)
            
        except Exception as e:
            logger.error(f"Error checking for duplicate: {e}")
            return DuplicateCheckResult(is_duplicate=False)
        finally:
            if conn:
                self.return_connection(conn)
    
    def create_task(self, task: Task) -> Optional[int]:
        """
        Create a new task in the tasks table.
        
        Args:
            task: Task object to create
            
        Returns:
            task_id if successful, None otherwise
        """
        conn = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            query = """
                INSERT INTO public.tasks (
                    log_id,
                    analysis,
                    solution,
                    status,
                    priority,
                    created_by_agent,
                    model_used,
                    confidence_score,
                    created_at,
                    updated_at
                ) VALUES (
                    %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW()
                )
                RETURNING task_id
            """
            
            import json
            cursor.execute(
                query,
                (
                    task.log_id,
                    json.dumps(task.analysis),
                    json.dumps(task.solution),
                    task.status,
                    task.priority,
                    task.created_by_agent,
                    task.model_used,
                    task.confidence_score
                )
            )
            
            task_id = cursor.fetchone()[0]
            conn.commit()
            
            logger.info(f"Task created successfully: task_id={task_id}")
            return task_id
            
        except Exception as e:
            logger.error(f"Error creating task: {e}")
            if conn:
                conn.rollback()
            return None
        finally:
            if conn:
                self.return_connection(conn)
    
    def update_task_status(
        self, 
        task_id: int, 
        status: str
    ) -> bool:
        """Update task status."""
        conn = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            query = """
                UPDATE public.tasks
                SET status = %s, updated_at = NOW()
                WHERE task_id = %s
            """
            
            cursor.execute(query, (status, task_id))
            conn.commit()
            
            logger.info(f"Task status updated: task_id={task_id}, status={status}")
            return True
            
        except Exception as e:
            logger.error(f"Error updating task status: {e}")
            if conn:
                conn.rollback()
            return False
        finally:
            if conn:
                self.return_connection(conn)
    
    def get_task_stats(self) -> Dict[str, Any]:
        """Get statistics about tasks."""
        conn = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            query = """
                SELECT 
                    status,
                    COUNT(*) as count,
                    AVG(confidence_score) as avg_confidence,
                    MAX(created_at) as last_created
                FROM public.tasks
                GROUP BY status
            """
            
            cursor.execute(query)
            stats = cursor.fetchall()
            
            return {row['status']: {
                'count': row['count'],
                'avg_confidence': float(row['avg_confidence']) if row['avg_confidence'] else 0,
                'last_created': row['last_created']
            } for row in stats}
            
        except Exception as e:
            logger.error(f"Error getting task stats: {e}")
            return {}
        finally:
            if conn:
                self.return_connection(conn)
    
    def test_connection(self) -> bool:
        """Test database connection."""
        conn = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            cursor.close()
            logger.info("Database connection test successful")
            return True
        except Exception as e:
            logger.error(f"Database connection test failed: {e}")
            return False
        finally:
            if conn:
                self.return_connection(conn)
