"""
Development utility script - can be used to test the agent with a single cycle.
"""
import sys
from pathlib import Path
import logging

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from agent_monitor.agent import AutonomousErrorAgent
from agent_monitor.config import AppConfig

# Setup basic logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)


def test_single_cycle():
    """Test a single monitoring cycle."""
    logger.info("Starting test of single monitoring cycle...")
    
    try:
        agent = AutonomousErrorAgent()
        tasks_created = agent.run_single_cycle()
        
        stats = agent.get_statistics()
        logger.info(f"Test cycle completed!")
        logger.info(f"Tasks created: {tasks_created}")
        logger.info(f"Statistics: {stats}")
        
        return True
        
    except Exception as e:
        logger.error(f"Test failed: {e}", exc_info=True)
        return False


if __name__ == "__main__":
    success = test_single_cycle()
    sys.exit(0 if success else 1)
