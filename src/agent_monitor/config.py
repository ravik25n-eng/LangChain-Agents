"""
Configuration module for the autonomous error monitoring agent.
"""
import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class DatabaseConfig:
    """Database configuration."""
    
    HOST: str = os.getenv("DB_HOST", "localhost")
    PORT: int = int(os.getenv("DB_PORT", "5432"))
    DATABASE: str = os.getenv("DB_NAME", "logs_db")
    USER: str = os.getenv("DB_USER", "postgres")
    PASSWORD: str = os.getenv("DB_PASSWORD", "postgres")
    
    @classmethod
    def get_connection_string(cls) -> str:
        """Get PostgreSQL connection string."""
        return (
            f"postgresql://{cls.USER}:{cls.PASSWORD}@"
            f"{cls.HOST}:{cls.PORT}/{cls.DATABASE}"
        )


class LLMConfig:
    """LLM configuration."""
    
    # Using Ollama for local LLM (open source, self-hosted)
    BASE_URL: str = os.getenv("LLM_BASE_URL", "http://localhost:11434")
    MODEL_NAME: str = os.getenv("LLM_MODEL", "mistral")  # mistral or llama2
    TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.3"))
    MAX_TOKENS: int = int(os.getenv("LLM_MAX_TOKENS", "2048"))
    

class AgentConfig:
    """Agent configuration."""
    
    # Polling interval in seconds
    POLL_INTERVAL: int = int(os.getenv("POLL_INTERVAL", "30"))
    
    # Number of records to process per poll
    BATCH_SIZE: int = int(os.getenv("BATCH_SIZE", "10"))
    
    # Number of records to process on first run (to catch up)
    INITIAL_BATCH_SIZE: int = int(os.getenv("INITIAL_BATCH_SIZE", "10"))
    
    # Similarity threshold for deduplication (0.0 to 1.0)
    SIMILARITY_THRESHOLD: float = float(os.getenv("SIMILARITY_THRESHOLD", "0.8"))
    
    # Max retries for database operations
    MAX_RETRIES: int = int(os.getenv("MAX_RETRIES", "3"))
    
    # Retry delay in seconds
    RETRY_DELAY: int = int(os.getenv("RETRY_DELAY", "5"))


class LoggingConfig:
    """Logging configuration."""
    
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE: str = os.getenv("LOG_FILE", "logs/agent.log")
    LOG_FORMAT: str = (
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )


class AppConfig:
    """Main application configuration."""
    
    # Environment
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    DEBUG: bool = os.getenv("DEBUG", "True").lower() == "true"
    
    # Database
    DATABASE = DatabaseConfig
    
    # LLM
    LLM = LLMConfig
    
    # Agent
    AGENT = AgentConfig
    
    # Logging
    LOGGING = LoggingConfig
