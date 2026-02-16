# 🐳 Local Docker Setup Guide - Run with Docker Compose

A complete guide to run the Autonomous Error Monitoring Agent locally using Docker and Docker Compose on Windows.

---

## 📋 Prerequisites

Before you start, ensure you have:

### Option 1: Docker Desktop (Recommended for Windows)

- **Windows 10/11 Pro/Enterprise** (or Home with WSL 2 update)
- **Docker Desktop** installed
  - Download from: https://www.docker.com/products/docker-desktop
  - Minimum: 4GB RAM allocated to Docker
  - Recommended: 8GB+ RAM
- **WSL 2 (Windows Subsystem for Linux 2)** enabled
  - Usually installed with Docker Desktop
  - Verify: `wsl --list --verbose`

### Option 2: Docker Standalone

- **Docker CLI** installed
- **Docker Daemon** running

### Verification

Check Docker installation:

```powershell
docker --version
# Expected: Docker version 20.10.0 or higher

docker-compose --version
# Expected: Docker Compose version 2.0.0 or higher
```

---

## ✅ Step-by-Step Docker Setup

### Step 1: Verify Docker Desktop is Running

Ensure Docker Desktop is started:

```powershell
docker ps
```

**Expected output:**
```
CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
```

**If Docker is not running:**
- Windows: Search for "Docker Desktop" → Launch it
- Wait 30 seconds for Docker daemon to start
- Try `docker ps` again

---

### Step 2: Navigate to Project Directory

```powershell
cd d:\Models\LangChain-Agents
```

**Verify project structure:**

```powershell
ls
```

Should show:
```
docker/
docker-compose.yml
src/
requirements.txt
.env
README.md
... (other files)
```

---

### Step 3: Review docker-compose.yml

The `docker-compose.yml` file defines two Docker services:

```powershell
notepad docker-compose.yml
```

**Key services:**

1. **ollama** - Local LLM server (Mistral model) - Runs in Docker
2. **agent** - Your error monitoring agent - Runs in Docker

**External service:**
- **PostgreSQL** - Running on your local Windows machine (not Docker)

The agent connects to your local PostgreSQL using `host.docker.internal`

---

### Step 4: Configure Environment File

Edit `.env` for Docker environment:

```powershell
notepad .env
```

**Your `.env` should be configured for local PostgreSQL:**

```env
# Database (Local Windows machine - NOT Docker)
DB_HOST=localhost        # Your local machine
DB_PORT=5432
DB_NAME=logs_db
DB_USER=postgres
DB_PASSWORD=your_password

# Ollama LLM (Docker service)
LLM_BASE_URL=http://localhost:11434  # Can be localhost since exposed on port 11434
LLM_MODEL=mistral

# Agent settings
POLL_INTERVAL=30
BATCH_SIZE=10
INITIAL_BATCH_SIZE=10
LOG_LEVEL=INFO
```

**Key points:**
- PostgreSQL runs on your Windows machine (not in Docker)
- Ollama runs in Docker but exposed to port 11434
- Docker agent uses `host.docker.internal` to reach your local PostgreSQL (handled automatically)

---

### Step 5: Build Docker Image (Optional)

Pre-build the agent Docker image:

```powershell
docker-compose build
```

**Expected output:**
```
Building agent
Step 1/12 : FROM python:3.11-slim as builder
 ---> 2a5f3e8c3f9e
Step 2/12 : WORKDIR /app
 ---> Using cache
...
Successfully built abc123def456
Successfully tagged error-agent:latest
```

**This pulls base images and installs dependencies (~5-10 minutes first time)**

---

### Step 6: Start Docker Services

Launch Ollama and Agent (PostgreSQL is already running locally):

```powershell
docker-compose up -d
```

**Flags:**
- `-d` = Run in background (detached mode)
- Without `-d` = See live logs in console

**Expected output:**
```
[+] Running 2/2
 ✔ Container ollama                     Created                                                                                    0.1s
 ✔ Container error_agent                Created                                                                                    0.1s
```

**Wait for services to fully start** (~30-60 seconds):
- Ollama: Loads Mistral model into memory
- Agent: Connects to your local PostgreSQL and Ollama

---

### Step 7: Verify Services Are Running

Check service status:

```powershell
docker-compose ps
```

**Expected output:**
```
NAME                COMMAND                  SERVICE             STATUS              PORTS
error_agent         "python -m src.main"     agent               Up 5 seconds
ollama              "/bin/ollama serve"      ollama              Up 8 seconds        11434/tcp
```

**Status should be `Up` for both services:**

| Service | Status | What to check |
|---------|--------|---------------|
| ollama | Up | LLM model loaded |
| agent | Up | Agent processing errors |

**PostgreSQL is running locally on your Windows machine** ✅

---

### Step 8: Check Service Connectivity

Verify each service is accessible:

**Test PostgreSQL (Local):**
```powershell
psql -U postgres -h localhost -d logs_db -c "SELECT 1;"
```

**Expected output:**
```
 ?column?
----------
        1
(1 row)
```

**Test Ollama (Docker):**
```powershell
docker exec ollama curl -s http://ollama:11434/api/tags | ConvertFrom-Json | Select-Object -ExpandProperty models
```

**Expected output:**
```
name                 size                digest
----                 ----                ------
mistral:latest       4107846819          f438d7ac2d3...
```

**Test Agent (Docker):**
```powershell
docker logs error_agent --tail 10
```

**Expected output:**
```
[INFO] Starting Autonomous Error Monitoring Agent...
[INFO] AutonomousErrorAgent initialized
[INFO] [Iteration 1] Starting monitoring cycle...
[INFO] Found 0 new errors to process
```

---

## 📊 Monitor Services

### View Live Logs

Watch agent logs in real-time:

```powershell
docker logs error_agent -f
```

**Flags:**
- `-f` = Follow logs (live stream)
- `--tail 50` = Show last 50 lines

**Stop watching:** Press `Ctrl + C`

---

### View All Service Logs

Monitor all three services:

```powershell
docker-compose logs -f
```

**Output format:**
```
postgres_1  | 2026-02-15 10:30:45.123 UTC [25] LOG:  database system is ready to accept connections
ollama_1    | 2026-02-15 10:30:50.456 [info] listening on 0.0.0.0:11434
error_agent_1 | [INFO] Starting Autonomous Error Monitoring Agent...
```

---

### Check Service Performance

View resource usage:

```powershell
docker stats
```

**Shows real-time:**
- CPU usage
- Memory usage
- Network I/O
- Block I/O

**Example output:**
```
CONTAINER ID   NAME        CPU %     MEM USAGE / LIMIT     MEM %     NET I/O       BLOCK I/O
abc123          logs_db     0.5%      150MiB / 7.7GiB       1.9%      1.2kB / 2kB   0B / 0B
def456          ollama      15.0%     2.5GiB / 7.7GiB       32.5%     500B / 500B   100MB / 0B
ghi789          error_agent 2.0%      200MiB / 7.7GiB       2.6%      1.5kB / 1kB   0B / 0B
```

---

### Access Database (Local)

Connect to your local PostgreSQL:

```powershell
psql -U postgres -h localhost -d logs_db
```

**Interactive PostgreSQL prompt:**
```
postgres=# SELECT COUNT(*) FROM tasks;
 count
-------
    12
(1 row)

postgres=# \dt  # List tables
postgres=# \q   # Quit
```

---

## ✅ Verify Agent is Working

### Insert Test Error

Insert a test error to process (using local PostgreSQL):

```powershell
psql -U postgres -h localhost -d logs_db -c "
INSERT INTO logs_lambda (type, err_type, function, file, messages) 
VALUES ('ERROR', 'TestConnectionError', 'test_function', 'test.py', 'Test database connection error');
"
```

### Watch Agent Process It

Monitor logs for processing:

```powershell
docker logs error_agent -f --tail 20
```

**Look for:**
```
[INFO] Found 1 new errors to process
[INFO] Processing error 1/1: log_id=12345, type=TestConnectionError
[INFO] Task created successfully: task_id=789, priority=high
```

---

### Verify Task In Database

Check if task was created (using local PostgreSQL):

```powershell
psql -U postgres -h localhost -d logs_db -c "
SELECT task_id, log_id, status, priority FROM tasks ORDER BY created_at DESC LIMIT 1;"
```

**Expected output:**
```
 task_id | log_id | status   | priority
---------+--------+----------+----------
       1 |  12345 | analyzed | high
(1 row)
```

---

## 🛑 Stop Services

### Stop All Services (Keep Data)

```powershell
docker-compose stop
```

**Expected output:**
```
[+] Stopping 3/3
 ✔ Container error_agent                Stopped                                                                                    1.5s
 ✔ Container ollama                     Stopped                                                                                   10.5s
 ✔ Container logs_db                    Stopped                                                                                    2.0s
```

**Services stopped but data persists**

---

### Restart Services

```powershell
docker-compose start
```

**Services resume with previous data intact**

---

### Remove Services (Delete Data)

```powershell
docker-compose down
```

**Expected output:**
```
[+] Running 3/3
 ✔ Container error_agent        Removed                                                                                          10.1s
 ✔ Container ollama             Removed                                                                                           0.3s
 ✔ Container logs_db            Removed                                                                                           0.1s
 ✔ Network error_agent_default  Removed                                                                                           0.1s
```

**Containers removed but volumes (database data) may persist**

---

### Remove Everything (Clean Slate)

```powershell
docker-compose down -v
```

**Flags:**
- `-v` = Remove named volumes (deletes database data)

**Use this to completely reset**

---

## 🔧 Debugging Steps

### Issue 1: Containers Won't Start

**Check Docker daemon is running:**

```powershell
docker ps
```

**If error "Cannot connect to Docker daemon":**
- Start Docker Desktop
- Wait 30 seconds
- Try again

---

### Issue 2: PostgreSQL Connection Issues (Local)

**If agent can't connect to local PostgreSQL:**

Check PostgreSQL is running on Windows:

```powershell
# Check if PostgreSQL service is running
Get-Service PostgreSQL* 

# Or test connection
psql -U postgres -h localhost
```

**If PostgreSQL is not running:**
- Start service: `Start-Service PostgreSQL-x64-15` (version may vary)
- Or search for pgAdmin and start it

**If connection fails, verify `.env`:**
```env
DB_HOST=localhost     # Your Windows machine
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=your_password
```

**Then restart Agent:**
```powershell
docker-compose restart agent
```

---

### Issue 3: Ollama Model Not Loaded

**Check Ollama logs:**

```powershell
docker logs ollama --tail 20
```

**If model isn't loaded:**

```powershell
# Pull model manually
docker exec ollama ollama pull mistral
```

**Wait for ~4GB download to complete**

---

### Issue 4: Agent Can't Connect to Database (Local PostgreSQL)

**Error in agent logs:**
```
[ERROR] Error fetching new errors: connection refused
```

**Solutions:**

1. **Check PostgreSQL is running locally:**
   ```powershell
   psql -U postgres -h localhost -d logs_db -c "SELECT 1;"
   ```

2. **Verify `.env` settings:**
   ```env
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=logs_db
   DB_USER=postgres
   DB_PASSWORD=your_password
   ```

3. **Test Docker agent can reach local machine:**
   ```powershell
   docker exec error_agent ping host.docker.internal
   ```

4. **Restart agent:**
   ```powershell
   docker-compose restart agent
   ```

---

### Issue 5: Agent Can't Connect to Ollama

**Error in agent logs:**
```
[ERROR] Error during error analysis: Failed to connect to Ollama
```

**Solutions:**

1. **Check Ollama is running:**
   ```powershell
   docker ps | findstr ollama
   ```

2. **Verify `.env` has correct Ollama endpoint:**
   ```env
   LLM_BASE_URL=http://ollama:11434  # NOT localhost!
   ```

3. **Test Ollama connectivity:**
   ```powershell
   docker exec ollama curl -s http://localhost:11434/api/tags
   ```

4. **Restart agent:**
   ```powershell
   docker-compose restart agent
   ```

---

### Issue 6: Out of Memory

**Problem:** Services running slowly or crashing

**Check memory:**
```powershell
docker stats
```

**Solutions:**

1. **Allocate more RAM to Docker Desktop:**
   - Open Docker Desktop settings
   - Resources → Memory slider
   - Increase to 8GB or more
   - Click "Apply & Restart"

2. **Use smaller LLM model:**
   ```env
   LLM_MODEL=neural-chat  # Smaller than mistral
   ```
   
   Then:
   ```powershell
   docker-compose restart ollama
   docker exec ollama ollama pull neural-chat
   ```

3. **Reduce batch size:**
   ```env
   BATCH_SIZE=5  # Process fewer errors at once
   ```

---

### Issue 7: Database Tables Don't Exist

**Error:** "relation 'logs_lambda' does not exist"

**Initialize schema:**

```powershell
docker exec logs_db psql -U postgres -d logs_db -f /sql/init_tables.sql
```

**If file not mounted, create manually:**

```powershell
docker exec logs_db psql -U postgres -d logs_db << 'EOF'
CREATE TABLE IF NOT EXISTS logs_lambda (
    log_id bigserial,
    timestamp timestamptz not null default now(),
    type varchar(50) not null,
    function varchar(255),
    file varchar(500),
    err_type varchar(255),
    tags jsonb,
    lambda_function varchar(100) null,
    primary key(log_id,timestamp)
);

CREATE TABLE IF NOT EXISTS logs_lambda_details (
    log_id bigserial primary key,
    messages text,
    stack_trace jsonb,
    extra jsonb
);

CREATE TABLE IF NOT EXISTS tasks (
    task_id BIGSERIAL PRIMARY KEY,
    log_id bigserial NOT NULL,
    analysis JSONB NOT NULL,
    solution JSONB NOT NULL,
    status VARCHAR(50) DEFAULT 'pending',
    priority VARCHAR(20) DEFAULT 'medium',
    created_by_agent VARCHAR(100) DEFAULT 'ai_agent',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    model_used VARCHAR(200),
    confidence_score NUMERIC(5,2)
);
EOF
```

---

### Issue 8: Ollama Port Already in Use

**Problem:** Ollama container won't start, "port 11434 already in use"

**Solution: Check what's using the port**

```powershell
netstat -ano | findstr :11434
```

**If it's another Docker container:**
```powershell
docker stop <container_id>
```

**If it's local Ollama service:**
```powershell
# Stop Ollama service
Get-Process ollama | Stop-Process -Force

# Wait 5 seconds
Start-Sleep 5

# Start Docker Compose again
docker-compose up -d
```

**Or change Docker port mapping:**

Edit `docker-compose.yml`:
```yaml
ollama:
  ports:
    - "11435:11434"  # Changed from 11434:11434
```

Then update `.env`:
```env
LLM_BASE_URL=http://localhost:11435
```

Restart:
```powershell
docker-compose down
docker-compose up -d
```

---

### Issue 9: Docker Compose Command Not Found

**Error:** "docker-compose: command not found"

**Solutions:**

1. **For Older Docker Desktop:** Install docker-compose separately
   ```powershell
   pip install docker-compose
   ```

2. **Use new syntax:**
   ```powershell
   docker compose up -d  # Without hyphen
   ```

3. **Verify installation:**
   ```powershell
   docker-compose --version
   docker compose --version
   ```

---

### Issue 10: Permission Denied

**Error:** "permission denied" when accessing volumes

**Solutions:**

1. **Run PowerShell as Administrator**
   - Right-click PowerShell
   - "Run as administrator"

2. **Check file permissions:**
   ```powershell
   ls -la d:\Models\LangChain-Agents
   ```

3. **Reset Docker context:**
   ```powershell
   docker-compose down -v
   docker-compose up -d
   ```

---

## 🔍 Advanced Debugging

### View Container Internals

Execute command inside container:

```powershell
docker exec error_agent ls -la /app
```

**List files inside container**

---

### Access Container Shell

```powershell
docker exec -it error_agent bash
```

**Interactive shell inside container:**
```bash
# Inside container bash shell
ls /app
cat logs/agent.log
exit  # To exit
```

---

### Check Container Networking

Test connectivity between containers:

```powershell
docker exec error_agent curl -v http://ollama:11434/api/tags
```

---

### View Container Environment Variables

```powershell
docker exec error_agent env
```

**Shows all environment variables inside container**

---

### Rebuild Image (After Code Changes)

If you modify code, rebuild:

```powershell
docker-compose up -d --build
```

**Flags:**
- `--build` = Rebuild image before starting

---

### View Image Layers

Debug Docker image:

```powershell
docker history error_agent:latest
```

**Shows each layer in the image**

---

## 📋 Quick Reference - Docker Commands

| Task | Command |
|------|---------|
| Check Docker running | `docker ps` |
| Start all services | `docker-compose up -d` |
| Stop all services | `docker-compose stop` |
| Remove all services | `docker-compose down` |
| Remove with data | `docker-compose down -v` |
| View logs | `docker-compose logs -f` |
| View agent logs | `docker logs error_agent -f` |
| Check status | `docker-compose ps` |
| Build images | `docker-compose build` |
| Access PostgreSQL | `docker exec -it logs_db psql -U postgres -d logs_db` |
| Access Ollama | `docker exec ollama ollama list` |
| Test connectivity | `docker ps \| findstr <service>` |
| Resource usage | `docker stats` |
| Execute cmd | `docker exec <container> <command>` |
| Access shell | `docker exec -it <container> bash` |

---

## ✨ Docker Compose File Breakdown

### PostgreSQL (Local Windows Machine)

PostgreSQL runs directly on your Windows machine, **NOT in Docker**.

**To verify it's running:**

```powershell
psql -U postgres -h localhost -c "SELECT version();"
```

---

### Ollama Service (Docker)

```yaml
ollama:
  image: ollama/ollama:latest
  ports:
    - "11434:11434"  # Local:Container
  volumes:
    - ollama_data:/root/.ollama  # Cache models
  environment:
    - OLLAMA_HOST=0.0.0.0:11434
```

**What it does:**
- Runs Ollama LLM server in a container
- Loads Mistral model into memory (~2.5GB)
- Exposes port 11434 for agent communication

---

### Agent Service (Docker)

```yaml
agent:
  build:
    context: .
    dockerfile: docker/Dockerfile
  depends_on:
    ollama:
      condition: service_healthy
  environment:
    - DB_HOST=host.docker.internal  # Reach local Windows machine
    - LLM_BASE_URL=http://ollama:11434  # Docker service
  volumes:
    - ./logs:/app/logs  # Local logs folder
```

**What it does:**
- Builds agent image from Dockerfile
- Waits for Ollama to be healthy
- Connects to local PostgreSQL via `host.docker.internal`
- Connects to Ollama using service name
- Saves logs locally

---

## 💾 Data Persistence

### Named Volumes

Data saved in volumes:

```powershell
# List volumes
docker volume ls

# Inspect volume
docker volume inspect langchain-agents_postgres_data
```

### Mount Points

Local folder mapped to container:

```yaml
volumes:
  - ./logs:/app/logs  # Local ./logs → Container /app/logs
```

**Files in container `/app/logs/` appear in local `./logs/`**

---

## 🚀 Production Considerations

### Current Setup (Development)

```powershell
docker-compose up -d
```

✅ Good for local testing  
❌ Not for production

### For Production (AWS)

See [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) for:
- ECS Fargate deployment
- RDS managed database
- Secrets management
- Load balancing
- Monitoring & alerts

---

## 📚 Additional Resources

- **[README.md](README.md)** - Full project documentation
- **[LOCAL_SETUP.md](LOCAL_SETUP.md)** - Direct Python setup (non-Docker)
- **[DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)** - AWS deployment
- **[Official Docker Docs](https://docs.docker.com/)** - Docker reference

---

## ✅ Success Checklist

- [ ] PostgreSQL is running on Windows (local machine)
- [ ] Docker Desktop installed and running
- [ ] `docker-compose` command works
- [ ] `.env` file configured with local PostgreSQL
- [ ] `docker-compose up -d` completes successfully
- [ ] Both services show "Up" status (ollama, agent)
- [ ] Local PostgreSQL connects: `psql -U postgres -h localhost`
- [ ] Ollama model loaded (can curl API)
- [ ] Agent logs show "Starting monitoring cycle"
- [ ] Test error inserted and processed
- [ ] Task created in local database
- [ ] `docker logs` shows no errors

---

## 🎯 Getting Started

1. **Ensure PostgreSQL is running on Windows:**
   ```powershell
   psql -U postgres -h localhost -c "SELECT 1;"
   ```

2. **Start Docker services (Ollama + Agent):**
   ```powershell
   docker-compose up -d
   ```

3. **Monitor logs:**
   ```powershell
   docker-compose logs -f
   ```

4. **Insert test error:**
   ```powershell
   psql -U postgres -h localhost -d logs_db -c "
   INSERT INTO logs_lambda (type, err_type, function, file) 
   VALUES ('ERROR', 'TestError', 'func', 'file.py');"
   ```

5. **Watch agent process:**
   ```powershell
   docker logs error_agent -f
   ```

6. **Stop services:**
   ```powershell
   docker-compose down
   ```

---

## 🎉 You're Ready!

Your agent is now running in Docker locally with all dependencies orchestrated.

**Enjoy autonomous error monitoring! 🚀**

---

## 📞 Need Help?

1. Check troubleshooting section above
2. View detailed logs: `docker-compose logs`
3. Test individual services: `docker exec <service> <command>`
4. See full documentation in [README.md](README.md)
