# 🤖 Autonomous Error Monitoring Agent - LangChain Edition

A fully autonomous, self-hosted error monitoring agent built with LangChain that continuously monitors PostgreSQL error logs, analyzes errors using local LLMs, and creates intelligent tasks without human intervention.

## 📋 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Detailed Setup Instructions](#detailed-setup-instructions)
- [Configuration](#configuration)
- [Running the Agent](#running-the-agent)
- [Project Structure](#project-structure)
- [API & Usage](#api--usage)
- [Best Practices & Improvements](#best-practices--improvements)
- [Troubleshooting](#troubleshooting)
- [AWS Deployment](#aws-deployment)

---

## 🎯 Overview

This agent provides:

✅ **Autonomous Operation**: Runs continuously without human interaction
✅ **Self-Hosted**: Everything runs locally (Windows PC or Docker)
✅ **Open Source**: Uses Ollama + Mistral LLM (free, no API keys)
✅ **Intelligent Analysis**: LLM-powered error root cause analysis
✅ **Deduplication**: Avoids redundant analysis of similar errors
✅ **PostgreSQL Integration**: Direct database connectivity
✅ **Production Ready**: Logging, error handling, connection pooling

### LLM Choice: Ollama + Mistral

- **Why Mistral?** Small, fast, accurate for error analysis (7B parameters)
- **Why Ollama?** Easy Windows install, no Python complexities
- **Alternatives**: Llama 2, Neural Chat, or any GGUF model

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│         PostgreSQL Database                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │ logs_lambda  │  │logs_lambda   │  │    tasks     │  │
│  │              │  │_details      │  │              │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  │
└──────────────────────┬──────────────────────────────────┘
                       │ Monitors & Writes
                       │
┌──────────────────────▼──────────────────────────────────┐
│      Autonomous Error Agent (Python + LangChain)       │
│  ┌────────────────────────────────────────────────┐   │
│  │ 1. Poll Database (30s interval)                │   │
│  │ 2. Check for Duplicates                        │   │
│  │ 3. Analyze with LLM (Root Cause)               │   │
│  │ 4. Generate Solution                           │   │
│  │ 5. Assess Criticality & Priority               │   │
│  │ 6. Create Task in Database                     │   │
│  └────────────────────────────────────────────────┘   │
└──────────────────────┬──────────────────────────────────┘
                       │ HTTP Call
                       │
┌──────────────────────▼──────────────────────────────────┐
│    Ollama (Local LLM Server - Port 11434)              │
│           Running Mistral Model (7B)                    │
└─────────────────────────────────────────────────────────┘
```

**Flow**:
1. Agent polls `logs_lambda` every 30 seconds
2. For new ERROR entries, fetches details from `logs_lambda_details`
3. Checks if similar error was already analyzed
4. If new, sends error context to Ollama via LangChain
5. LLM analyzes and returns structured JSON (root cause, solution, criticality)
6. Agent creates task record in `tasks` table
7. Repeats indefinitely

---

## 📦 Prerequisites

### Windows System Requirements

- **OS**: Windows 10/11
- **RAM**: 16GB+ (8GB minimum, but 16GB+ recommended for LLM)
- **Disk**: 50GB+ for Ollama models
- **Processor**: Modern CPU (Intel/AMD with 6+ cores)

### Software Requirements

1. **Python 3.11+**
   ```powershell
   # Verify
   python --version
   ```

2. **PostgreSQL 14+** (Already running per your setup)
   ```powershell
   # Verify connection
   psql -U postgres -h localhost -d logs_db -c "SELECT version();"
   ```

3. **Ollama** (Local LLM Server)
   - Download: https://ollama.ai/download
   - For Windows: Download .exe installer
   - Install and start Ollama

4. **Git** (Optional, for version control)

5. **VS Code** (Already have)

---

## 🚀 Quick Start

### Step 1: Clone/Navigate to Project

```powershell
cd d:\Models\LangChain-Agents
```

### Step 2: Set Up Python Environment

```powershell
# Create virtual environment
python -m venv venv

# Activate it
.\venv\Scripts\Activate.ps1

# If you get execution policy error, run:
# Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Step 3: Install Ollama & Mistral Model

```powershell
# 1. Download Ollama from https://ollama.ai/download
# 2. Install it (run .exe installer)
# 3. In PowerShell, pull Mistral model:

ollama pull mistral

# This downloads ~5GB model (one-time)
# Verify it's running:
curl http://localhost:11434/api/tags
```

### Step 4: Install Python Dependencies

```powershell
# From project root, with venv activated
pip install -r requirements.txt
```

### Step 5: Configure Environment

```powershell
# Copy example config
Copy-Item .env.example .env

# Edit .env with your database credentials
# (use VS Code or notepad)
```

### Step 6: Create Required Tables (If Not Exist)

```powershell
psql -U postgres -h localhost -d logs_db -f sql/init_tables.sql
```

(See SQL script section below)

### Step 7: Run the Agent

```powershell
# From project root, venv activated
python src\main.py
```

**Output** should show:
```
╔══════════════════════════════════════════════════════════════╗
║   Autonomous Error Monitoring Agent - LangChain Edition     ║
╚══════════════════════════════════════════════════════════════╝

DATABASE:
  Host: localhost:5432
  Database: logs_db
  
LLM:
  Model: mistral
  Base URL: http://localhost:11434
  
...

[INFO] Starting Autonomous Error Monitoring Agent...
[INFO] [Iteration 1] Starting monitoring cycle...
```

---

## 📝 Detailed Setup Instructions

### 1. Python Environment Setup

```powershell
# Create venv
python -m venv venv

# Activate on Windows (PowerShell)
.\venv\Scripts\Activate.ps1

# OR activate on Windows (cmd.exe)
venv\Scripts\activate.bat

# Deactivate when done
deactivate
```

### 2. Ollama Setup

**Windows Installation**:

1. Download from https://ollama.ai/download
2. Run installer (ollama-windows.exe)
3. Restart your system
4. Test in PowerShell:
   ```powershell
   # Check if running
   Get-Process ollama -ErrorAction SilentlyContinue
   
   # Or check via HTTP
   Invoke-WebRequest http://localhost:11434/api/tags
   ```

**Pull Mistral Model**:

```powershell
# This is a one-time operation (~5GB download)
ollama pull mistral

# List available models
ollama list
```

### 3. Database Initialization

Create the SQL initialization file at `sql/init_tables.sql`:

```sql
-- Run this once to create required tables structure
-- (Your tables already exist, but here's validation)

-- Check logs_lambda table
\d logs_lambda

-- Check logs_lambda_details table
\d logs_lambda_details

-- Check tasks table
\d tasks

-- If tasks table doesn't exist, create it:
CREATE TABLE tasks (
    task_id          BIGSERIAL PRIMARY KEY,
    log_id           bigserial NOT NULL,
    analysis         JSONB NOT NULL,
    solution         JSONB NOT NULL,
    status           VARCHAR(50) NOT NULL DEFAULT 'pending',
    priority         VARCHAR(20) DEFAULT 'medium',
    created_by_agent VARCHAR(100) DEFAULT 'ai_agent',
    created_at       TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at       TIMESTAMP NOT NULL DEFAULT NOW(),
    model_used       VARCHAR(200),
    confidence_score NUMERIC(5,2)
);

-- Create index for faster queries
CREATE INDEX idx_tasks_log_id ON tasks(log_id);
CREATE INDEX idx_tasks_status ON tasks(status);
CREATE INDEX idx_tasks_priority ON tasks(priority);
```

### 4. Environment Configuration

Edit `.env` file:

```env
# Database
DB_HOST=localhost
DB_PORT=5432
DB_NAME=logs_db
DB_USER=postgres
DB_PASSWORD=your_postgres_password

# Ollama LLM
LLM_BASE_URL=http://localhost:11434
LLM_MODEL=mistral  # or llama2, neural-chat
LLM_TEMPERATURE=0.3  # Lower = more deterministic

# Agent behavior
POLL_INTERVAL=30  # Check every 30 seconds
BATCH_SIZE=10     # Process up to 10 errors per cycle
SIMILARITY_THRESHOLD=0.8  # 80% similarity = duplicate

# Logging
LOG_LEVEL=INFO    # or DEBUG, WARNING, ERROR
LOG_FILE=logs/agent.log
```

---

## ⚙️ Configuration

### config.py Hierarchy

```python
AppConfig
├── DATABASE
│   ├── HOST
│   ├── PORT
│   ├── DATABASE
│   ├── USER
│   └── PASSWORD
├── LLM
│   ├── BASE_URL
│   ├── MODEL_NAME
│   ├── TEMPERATURE
│   └── MAX_TOKENS
├── AGENT
│   ├── POLL_INTERVAL (seconds)
│   ├── BATCH_SIZE (errors per cycle)
│   ├── SIMILARITY_THRESHOLD (0.0-1.0)
│   ├── MAX_RETRIES
│   └── RETRY_DELAY
└── LOGGING
    ├── LOG_LEVEL
    ├── LOG_FILE
    └── LOG_FORMAT
```

### Recommended Settings by Use Case

**Development**:
```env
POLL_INTERVAL=10
LOG_LEVEL=DEBUG
DEBUG=True
```

**Production (Cloud)**:
```env
POLL_INTERVAL=30
LOG_LEVEL=INFO
DEBUG=False
LLM_TEMPERATURE=0.2  # More consistent
```

---

## 🏃 Running the Agent

### Option 1: Direct Python (Windows PowerShell)

```powershell
# Navigate to project
cd d:\Models\LangChain-Agents

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Ensure Ollama is running
# (should be running from system start or run: ollama serve)

# Run agent
python src\main.py

# You should see:
# ✓ Database connection successful
# ✓ LLM model loaded
# ✓ Starting monitoring cycle...
```

### Option 2: Docker Compose (All Services)

```powershell
# From project root
docker-compose up -d

# Check logs
docker-compose logs -f agent

# Stop
docker-compose down
```

### Option 3: Test Single Cycle

```powershell
# Run one monitoring cycle to test setup
python test_agent.py

# Output shows:
# - Errors fetched
# - Analysis performed
# - Tasks created
# - Statistics
```

### Keeping Agent Running (Windows)

**Using PowerShell Task Scheduler**:

```powershell
# Create scheduled task
$trigger = New-ScheduledTaskTrigger -AtStartup
$action = New-ScheduledTaskAction -Execute "powershell.exe" `
  -Argument "-NoExit -Command 'cd d:\Models\LangChain-Agents; .\venv\Scripts\Activate.ps1; python src\main.py'"
Register-ScheduledTask -TaskName "ErrorAgent" -Trigger $trigger -Action $action -RunLevel Highest
```

**Or using NSSM (Non-Sucking Service Manager)**:

```powershell
# Download NSSM from https://nssm.cc/download
# Extract and run:

# In NSSM directory
.\nssm.exe install ErrorAgent "powershell.exe" `
  "-NoExit -Command 'cd d:\Models\LangChain-Agents; .\venv\Scripts\Activate.ps1; python src\main.py'"

# Start service
Start-Service ErrorAgent

# Check status
Get-Service ErrorAgent
```

**Or simple batch script** (`run_agent.bat`):

```batch
@echo off
cd /d d:\Models\LangChain-Agents
call venv\Scripts\activate.bat
python src\main.py
pause
```

---

## 📁 Project Structure

```
d:\Models\LangChain-Agents\
├── src/
│   ├── agent_monitor/
│   │   ├── __init__.py              # Package exports
│   │   ├── config.py                # Configuration management
│   │   ├── models.py                # Data models (ErrorLog, Task, etc.)
│   │   ├── database.py              # PostgreSQL connection & queries
│   │   ├── analyzer.py              # Error analysis using LLM
│   │   └── agent.py                 # Main agent loop logic
│   └── main.py                      # Entry point
├── docker/
│   └── Dockerfile                   # Docker image definition
├── logs/
│   └── agent.log                    # Agent logs (created at runtime)
├── sql/
│   └── init_tables.sql              # Database initialization (optional)
├── .env                             # Environment variables (git-ignored)
├── .env.example                     # Example environment file
├── .gitignore                       # Git ignore rules
├── requirements.txt                 # Python dependencies
├── docker-compose.yml               # Docker Compose orchestration
├── test_agent.py                    # Test runner for single cycle
└── README.md                        # This file
```

---

## 💻 API & Usage

### Running in Code

```python
from src.agent_monitor.agent import AutonomousErrorAgent

# Initialize
agent = AutonomousErrorAgent()

# Option 1: Run continuously
agent.start()  # Runs until KeyboardInterrupt (Ctrl+C)

# Option 2: Run single cycle (testing)
tasks_created = agent.run_single_cycle()
print(f"Created {tasks_created} tasks")

# Get statistics
stats = agent.get_statistics()
print(stats)
# {
#     'total_errors_processed': 45,
#     'total_tasks_created': 42,
#     'total_duplicates_found': 3,
#     'task_statistics': {...}
# }
```

### Direct Database Queries

```python
from src.agent_monitor.database import DatabaseManager

db = DatabaseManager()

# Fetch new errors
errors = db.fetch_new_errors(batch_size=10)
for error in errors:
    print(f"Error: {error.err_type} in {error.function}")

# Get stats
stats = db.get_task_stats()
print(f"Pending: {stats['pending']['count']}")
```

### Error Analysis

```python
from src.agent_monitor.analyzer import ErrorAnalyzer
from src.agent_monitor.models import ErrorLog

analyzer = ErrorAnalyzer()
error = ErrorLog(...)
result = analyzer.analyze_error(error)

print(result['analysis'])    # Root cause analysis
print(result['solution'])    # Recommended fix
print(result['criticality']) # Impact assessment
print(result['priority'])    # Task priority
```

---

## 🎯 Best Practices & Improvements

### 1. **Scalability**

```python
# Current: Single-threaded polling
# Improvement: Use AsyncIO or thread pool

from concurrent.futures import ThreadPoolExecutor

class ScalableAgent(AutonomousErrorAgent):
    def __init__(self, max_workers=4):
        super().__init__()
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
    
    def _process_errors_parallel(self, errors):
        futures = [
            self.executor.submit(self._process_error, error)
            for error in errors
        ]
        for future in futures:
            future.result()
```

### 2. **Error Caching & Vectorization**

```python
# Improvement: Cache error embeddings for better deduplication

from langchain.embeddings import HuggingFaceEmbeddings
from langchain.vectorstores import FAISS

class SmartAnalyzer(ErrorAnalyzer):
    def __init__(self):
        super().__init__()
        self.embeddings = HuggingFaceEmbeddings()
        self.vector_store = None
    
    def check_similarity_vectorized(self, error_text):
        # Use embedding similarity instead of text matching
        embedding = self.embeddings.embed_query(error_text)
        similar = self.vector_store.similarity_search_by_vector(embedding, k=5)
        return similar
```

### 3. **Intelligent Batching**

```python
# Improvement: Group related errors, process together

def group_related_errors(errors):
    groups = {}
    for error in errors:
        key = (error.err_type, error.function)
        if key not in groups:
            groups[key] = []
        groups[key].append(error)
    return groups

# Process groups, give agent context on patterns
```

### 4. **Metrics & Observability**

```python
# Improvement: Export Prometheus metrics

from prometheus_client import Counter, Histogram, start_http_server

errors_processed = Counter('errors_processed_total', 'Total errors processed')
analysis_time = Histogram('analysis_seconds', 'Time to analyze error')
tasks_created = Counter('tasks_created_total', 'Total tasks created')

# Start metrics server
start_http_server(8000)

# Use in agent
with analysis_time.time():
    result = analyzer.analyze_error(error)
```

### 5. **Feedback Loop**

```python
# Improvement: Learn from resolved tasks

class LearningAgent(AutonomousErrorAgent):
    def get_resolved_tasks(self):
        # Fetch tasks marked as 'resolved'
        stats = self.db_manager.get_task_stats()
        # Analyze what solutions worked
        # Adjust LLM temperature/prompts accordingly
        pass
```

### 6. **Rate Limiting & Backpressure**

```python
# Improvement: Respect LLM rate limits

import time
from functools import wraps

def rate_limit(calls_per_minute=30):
    min_interval = 60.0 / calls_per_minute
    last_called = [0.0]
    
    def decorator(func):
        def wrapper(*args, **kwargs):
            elapsed = time.time() - last_called[0]
            if elapsed < min_interval:
                time.sleep(min_interval - elapsed)
            result = func(*args, **kwargs)
            last_called[0] = time.time()
            return result
        return wrapper
    return decorator

@rate_limit(calls_per_minute=30)
def analyze_with_limit(self, error):
    return self.analyzer.analyze_error(error)
```

### 7. **Circuit Breaker Pattern**

```python
# Improvement: Handle LLM service failures gracefully

class CircuitBreaker:
    def __init__(self, failure_threshold=5, timeout=60):
        self.failure_count = 0
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.last_failure_time = None
        self.state = 'closed'  # closed, open, half-open
    
    def call(self, func, *args):
        if self.state == 'open':
            if time.time() - self.last_failure_time > self.timeout:
                self.state = 'half-open'
            else:
                raise Exception("Circuit breaker is open")
        
        try:
            result = func(*args)
            self.failure_count = 0
            self.state = 'closed'
            return result
        except Exception as e:
            self.failure_count += 1
            self.last_failure_time = time.time()
            if self.failure_count >= self.failure_threshold:
                self.state = 'open'
            raise
```

### 8. **Webhook Notifications**

```python
# Improvement: Alert external services

import requests

class NotifyingAgent(AutonomousErrorAgent):
    def _process_error(self, error_log):
        result = super()._process_error(error_log)
        
        # Send to Slack
        if result and result['priority'] in ['high', 'critical']:
            requests.post(
                os.getenv('SLACK_WEBHOOK'),
                json={
                    'text': f"⚠️ {result['priority'].upper()}: {error_log.err_type}",
                    'blocks': [...]
                }
            )
        return result
```

---

## 🔧 Troubleshooting

### Issue: "Connection refused to PostgreSQL"

```powershell
# Check if PostgreSQL is running
Get-Service PostgreSQL-x64-15  # or your version

# Or test manually
psql -U postgres -h localhost

# If fails, ensure PostgreSQL is started
Start-Service PostgreSQL-x64-15  # Windows Service name varies
```

### Issue: "Cannot connect to Ollama"

```powershell
# Check if Ollama is running
Get-Process ollama

# Or start Ollama
ollama serve

# Test connection
curl http://localhost:11434/api/tags

# If error, check port isn't in use
netstat -ano | findstr :11434
```

### Issue: "Model not found"

```powershell
# Ensure Mistral is pulled
ollama pull mistral

# Verify
ollama list

# Should show:
# REPO                TAG      ID              SIZE
# mistral:latest     7b       f438d7ac2d31    4.1 GB
```

### Issue: "Out of memory" in LLM

```env
# Reduce model or context size
LLM_MAX_TOKENS=1024  # Down from 2048

# Or switch to smaller model
LLM_MODEL=neural-chat  # Smaller than mistral
# Then: ollama pull neural-chat
```

### Issue: Agent hangs/freezes

```python
# Add timeout to LLM calls
llm = Ollama(
    ...
    timeout=30.0,  # 30 second timeout
)

# Or manually in analyzer
try:
    response = chain.run(..., timeout=30)
except TimeoutError:
    logger.warning("LLM response timeout")
```

### Issue: Database connection pool exhausted

```python
# Check connection pool settings
db = DatabaseManager(min_connections=1, max_connections=10)

# Monitor active connections
SELECT count(*) FROM pg_stat_activity;

# Check if connections leak
# Add logging to return_connection()
```

### Issue: Tasks not being created

```powershell
# Check logs
Get-Content logs/agent.log -Tail 50

# Manually test single cycle
python test_agent.py

# Verify database connectivity
python -c "from src.agent_monitor.database import DatabaseManager; db = DatabaseManager(); print(db.test_connection())"

# Check if there are new errors to process
psql -c "SELECT COUNT(*) FROM logs_lambda WHERE type='ERROR' AND timestamp > NOW() - INTERVAL '1 hour';"
```

---

## 🚀 AWS Deployment

### Prepare for AWS

1. **Docker Image**:
   ```powershell
   # Build image
   docker build -t error-agent:latest -f docker/Dockerfile .
   
   # Tag for AWS ECR
   docker tag error-agent:latest 123456789.dkr.ecr.us-east-1.amazonaws.com/error-agent:latest
   
   # Push to ECR
   docker push 123456789.dkr.ecr.us-east-1.amazonaws.com/error-agent:latest
   ```

2. **Environment Configuration**:
   - Store `.env` in AWS Secrets Manager
   - Reference in ECS task definition
   
3. **Database**:
   - Migrate to RDS PostgreSQL
   - Enable automated backups
   - Setup read replicas if needed

4. **Deployment Options**:
   - **ECS Fargate**: Serverless containers (recommended)
   - **EC2**: Traditional VMs
   - **Lambda**: For small workloads (less ideal, need async framework)

### ECS Fargate Task Definition

```json
{
  "family": "error-agent-task",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "1024",
  "memory": "2048",
  "containerDefinitions": [
    {
      "name": "error-agent",
      "image": "123456789.dkr.ecr.us-east-1.amazonaws.com/error-agent:latest",
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/error-agent",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      },
      "secrets": [
        {
          "name": "DB_HOST",
          "valueFrom": "arn:aws:secretsmanager:us-east-1:123456789:secret:error-agent-db-host"
        }
      ]
    }
  ]
}
```

### Monitoring in AWS

```python
# Use CloudWatch
import boto3

cloudwatch = boto3.client('cloudwatch')

def log_metric(name, value):
    cloudwatch.put_metric_data(
        Namespace='ErrorAgent',
        MetricData=[
            {
                'MetricName': name,
                'Value': value,
                'Unit': 'Count'
            }
        ]
    )

# In agent
log_metric('TasksCreated', self.total_tasks_created)
log_metric('ErrorsProcessed', self.total_errors_processed)
```

---

## 📊 Continuous Improvement Roadmap

- [ ] WebUI Dashboard for task monitoring
- [ ] Feedback mechanism to improve LLM prompts
- [ ] Vector similarity search for better deduplication
- [ ] Multi-model support (round-robin, ensemble)
- [ ] Workflow automation (auto-fix critical vulnerabilities)
- [ ] Slack/Teams integration for notifications
- [ ] A/B testing of different LLM models
- [ ] Cost optimization for cloud deployment

---

## 📞 Support & Questions

For issues or improvements:
1. Check [Troubleshooting](#troubleshooting) section
2. Review logs in `logs/agent.log`
3. Test with `python test_agent.py`
4. Check LLM connectivity: `curl http://localhost:11434/api/tags`

---

## 📜 License

Open source - Feel free to modify and deploy as needed.

---

**Happy autonomous error monitoring! 🚀**
