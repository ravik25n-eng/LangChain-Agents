"""
Main entry point for the autonomous error monitoring agent.
"""
import sys
import logging
import logging.handlers
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent))

from agent_monitor.config import AppConfig, LoggingConfig
from agent_monitor.agent import AutonomousErrorAgent


def setup_logging():
    """Configure logging for the application."""
    # Create logs directory if it doesn't exist
    log_dir = Path(LoggingConfig.LOG_FILE).parent
    log_dir.mkdir(parents=True, exist_ok=True)
    
    # Create logger
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, LoggingConfig.LOG_LEVEL))
    
    # Create formatter
    formatter = logging.Formatter(LoggingConfig.LOG_FORMAT)
    
    # File handler
    file_handler = logging.handlers.RotatingFileHandler(
        LoggingConfig.LOG_FILE,
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=5
    )
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    return logger


def print_startup_banner():
    """Print startup banner with configuration info."""
    banner = f"""
╔══════════════════════════════════════════════════════════════╗
║   Autonomous Error Monitoring Agent - LangChain Edition     ║
╚══════════════════════════════════════════════════════════════╝

CONFIGURATION:
  Environment: {AppConfig.ENVIRONMENT}
  Debug Mode: {AppConfig.DEBUG}
  
DATABASE:
  Host: {AppConfig.DATABASE.HOST}:{AppConfig.DATABASE.PORT}
  Database: {AppConfig.DATABASE.DATABASE}
  
LLM:
  Model: {AppConfig.LLM.MODEL_NAME}
  Base URL: {AppConfig.LLM.BASE_URL}
  Temperature: {AppConfig.LLM.TEMPERATURE}
  
AGENT:
  Poll Interval: {AppConfig.AGENT.POLL_INTERVAL}s
  Batch Size: {AppConfig.AGENT.BATCH_SIZE}
  Similarity Threshold: {AppConfig.AGENT.SIMILARITY_THRESHOLD}
  
LOGGING:
  Level: {LoggingConfig.LOG_LEVEL}
  File: {LoggingConfig.LOG_FILE}

══════════════════════════════════════════════════════════════
"""
    print(banner)


def main():
    """Main entry point."""
    # Setup logging
    logger = setup_logging()
    
    # Print startup banner
    print_startup_banner()
    
    logger.info("Starting Autonomous Error Monitoring Agent...")
    
    try:
        # Initialize and start the agent
        agent = AutonomousErrorAgent()
        agent.start()
        
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
