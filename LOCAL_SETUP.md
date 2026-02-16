# 🚀 Local Setup Guide - Run Locally on Windows

A simple, step-by-step guide to run the Autonomous Error Monitoring Agent on your local Windows PC.

---

## 📋 Prerequisites

Before you start, ensure you have:

- **Windows 10/11** installed
- **Python 3.11+** installed
  - Download from: https://www.python.org/downloads/
  - Verify: `python --version`
- **PostgreSQL 14+** running (with your database already setup)
  - Verify: `psql -U postgres -h localhost`
- **Ollama** installed with Mistral model
  - Download from: https://ollama.ai/download
  - Pull model: `ollama pull mistral`
- **Administrator access** to install packages

---

## ✅ Step-by-Step Setup

### Step 1: Navigate to Project Directory

Open **PowerShell** and navigate to the project folder:

```powershell
cd d:\Models\LangChain-Agents
```

Verify the folder structure:

```powershell
ls  # Should show src/, requirements.txt, setup.ps1, etc.
```

---

### Step 2: Create Virtual Environment

Create a Python virtual environment to isolate dependencies:

```powershell
python -m venv venv
```

**Expected output:**
```
(venv is created in the project directory)
```

**Verify it was created:**

```powershell
ls venv
```

Should show: `Lib`, `Scripts`, `pyvenv.cfg`

---

### Step 3: Activate Virtual Environment

Activate the virtual environment (Windows PowerShell):

```powershell
.\venv\Scripts\Activate.ps1
```

**If you get an execution policy error:**

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\venv\Scripts\Activate.ps1
```

**Expected output - Your prompt should now show `(venv)`:**

```powershell
(venv) PS d:\Models\LangChain-Agents>
```

**Note:** Virtual environment will be active in this PowerShell window until you run `deactivate`

---

### Step 4: Upgrade pip

Make sure pip (Python package manager) is up to date:

```powershell
python -m pip install --upgrade pip
```

**Expected output:**

```
Successfully installed pip-X.X.X
```

---

### Step 5: Install Python Dependencies

Install all required packages from `requirements.txt`:

```powershell
pip install -r requirements.txt
```

**This will install:**
- `langchain` - LangChain framework
- `psycopg2-binary` - PostgreSQL driver
- `ollama` - Ollama client
- `python-dotenv` - Environment variable management
- All other dependencies

**Expected output (may take 2-5 minutes):**

```
Collecting langchain==0.1.0
Downloading langchain-0.1.0-py3-none-any.whl
...
Successfully installed langchain-0.1.0 ollama-0.1.0 psycopg2-binary-2.9.9 ...
```

**Verify installation:**

```powershell
pip list
```

Should show all packages installed.

---

### Step 6: Configure Environment Variables

The project uses a `.env` file for configuration. Copy the example file:

```powershell
# File should already exist at: .env
# If not, create it from template:
Copy-Item .env.example .env
```

**Edit `.env` with your settings:**

```powershell
# Open in VS Code
code .env

# OR open in Notepad
notepad .env
```

**Update with your database credentials:**

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=logs_db
DB_USER=postgres
DB_PASSWORD=your_postgres_password  # Update this!
LLM_BASE_URL=http://localhost:11434
LLM_MODEL=mistral
POLL_INTERVAL=30
BATCH_SIZE=10
INITIAL_BATCH_SIZE=10
LOG_LEVEL=INFO
```

**Save the file** (Ctrl+S in VS Code)

---

### Step 7: Verify Database Connection

Test that PostgreSQL is accessible:

```powershell
psql -U postgres -h localhost -d logs_db -c "SELECT version();"
```

**Expected output:**

```
PostgreSQL 15.2 on x86_64-pc-linux-gnu, compiled by gcc (GCC) 9.4.0, 20210823 (Red Hat 9.4.0) ...
```

**If it fails:**
- Ensure PostgreSQL is running
- Check username and password in `.env`
- Verify database name exists

---

### Step 8: Ensure Ollama is Running

Verify Ollama (LLM server) is accessible:

```powershell
curl http://localhost:11434/api/tags
```

**Expected output:**

```json
{"models":[{"name":"mistral:latest","size":4107846819,"digest":"..."}]}
```

**If it fails:**
- Start Ollama: Search for "Ollama" in Start Menu → Launch
- Or in PowerShell: `ollama serve`
- Then try `curl http://localhost:11434/api/tags` again

---

## 🏃 Run the Application

### Option 1: Run Agent (Main Application)

Start the autonomous error monitoring agent:

```powershell
python src\main.py
```

**Expected startup output:**

```
╔══════════════════════════════════════════════════════════════╗
║   Autonomous Error Monitoring Agent - LangChain Edition     ║
╚══════════════════════════════════════════════════════════════╝

CONFIGURATION:
  Environment: development
  Debug Mode: True
  
DATABASE:
  Host: localhost:5432
  Database: logs_db
  
LLM:
  Model: mistral
  Base URL: http://localhost:11434
  
AGENT:
  Poll Interval: 30s
  Batch Size: 10
  
[INFO] Starting Autonomous Error Monitoring Agent...
[INFO] [Iteration 1] Starting monitoring cycle...
```

**Agent is now running!** It will:
- Poll database every 30 seconds
- Analyze new errors
- Create tasks
- Continue indefinitely until you stop it (Ctrl+C)

---

### Option 2: Test Single Cycle (Testing)

Run one monitoring cycle to test the setup:

```powershell
python test_agent.py
```

**Expected output:**

```
[INFO] Starting test of single monitoring cycle...
[INFO] AutonomousErrorAgent initialized
[INFO] [Iteration 1] Starting monitoring cycle...
[INFO] Found 0 new errors to process
[INFO] Test cycle completed!
[INFO] Statistics: {
  'total_errors_processed': 0,
  'total_tasks_created': 0,
  'total_duplicates_found': 0,
  'task_statistics': {}
}
```

This confirms the setup is working correctly.

---

## 🔍 Verify Agent is Working

### Check Logs

While agent is running, view logs in another PowerShell window:

```powershell
Get-Content logs/agent.log -Wait
```

**Will show real-time logs:**

```
2026-02-15 10:30:45,123 - agent_monitor.agent - INFO - [Iteration 1] Starting monitoring cycle at 2026-02-15 10:30:45.123456
2026-02-15 10:30:50,456 - agent_monitor.database - INFO - Fetched 3 new error logs
2026-02-15 10:30:52,789 - agent_monitor.agent - INFO - Processing error 1/3: log_id=12345, type=ConnectionError
...
```

---

### Check Database Tasks

Verify tasks are being created:

```powershell
psql -U postgres -h localhost -d logs_db -c "SELECT * FROM tasks LIMIT 5;"
```

**Expected output:**

```
 task_id | log_id | analysis | solution | status | priority | created_by_agent | created_at | model_used | confidence_score
---------+--------+----------+----------+--------+----------+------------------+------------+------------+------------------
       1 |  12345 | {...}    | {...}    | analyzed | high | ai_agent | 2026-02-15 | mistral | 0.85
       2 |  12346 | {...}    | {...}    | analyzed | medium | ai_agent | 2026-02-15 | mistral | 0.72
...
```

---

### Count Errors Processed

Check how many errors have been processed:

```powershell
psql -U postgres -h localhost -d logs_db -c "
  SELECT COUNT(*) as total_tasks, 
         COUNT(CASE WHEN status='analyzed' THEN 1 END) as analyzed,
         COUNT(CASE WHEN status='pending' THEN 1 END) as pending
  FROM tasks;"
```

**Expected output:**

```
 total_tasks | analyzed | pending
-------------+----------+---------
          42 |       42 |       0
```

---

## 🛑 Stop the Agent

To stop the agent gracefully:

```powershell
# In the terminal running the agent, press:
Ctrl + C
```

**Expected output:**

```
^C[INFO] Agent interrupted by user
[INFO] Shutting down agent...
[INFO] Session Statistics: Errors Processed=45, Tasks Created=43, Duplicates Found=2
[INFO] Agent shutdown completed
```

---

## 🔄 Deactivate Virtual Environment

When you're done, deactivate the virtual environment:

```powershell
deactivate
```

**Your prompt returns to normal** (no `(venv)` prefix):

```powershell
PS d:\Models\LangChain-Agents>
```

---

## 📋 Quick Reference - Commands Summary

| Task | Command |
|------|---------|
| Navigate to project | `cd d:\Models\LangChain-Agents` |
| Create venv | `python -m venv venv` |
| Activate venv | `.\venv\Scripts\Activate.ps1` |
| Upgrade pip | `python -m pip install --upgrade pip` |
| Install dependencies | `pip install -r requirements.txt` |
| Edit config | `notepad .env` or `code .env` |
| Test database | `psql -U postgres -h localhost -d logs_db -c "SELECT 1;"` |
| Test Ollama | `curl http://localhost:11434/api/tags` |
| Run agent | `python src\main.py` |
| Run test cycle | `python test_agent.py` |
| View logs | `Get-Content logs/agent.log -Wait` |
| Stop agent | `Ctrl + C` |
| Deactivate venv | `deactivate` |

---

## ❌ Troubleshooting

### Error: "python: command not found"

**Solution:** Python is not installed or not in PATH
- Download Python 3.11+ from https://python.org
- During installation, check "Add Python to PATH"
- Restart PowerShell

---

### Error: "Cannot activate venv script"

**Solution:** Execution policy blocked
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\venv\Scripts\Activate.ps1
```

---

### Error: "pip: command not found"

**Solution:** Ensure venv is activated
```powershell
# Check for (venv) in prompt
# If not present:
.\venv\Scripts\Activate.ps1
```

---

### Error: "Cannot connect to database"

**Solution:** PostgreSQL not running or wrong credentials
```powershell
# Verify PostgreSQL running
Get-Service PostgreSQL* 

# Check .env credentials
notepad .env

# Test connection
psql -U postgres -h localhost
```

---

### Error: "Cannot connect to Ollama"

**Solution:** Ollama not running
```powershell
# Start Ollama
ollama serve

# In new PowerShell window, test:
curl http://localhost:11434/api/tags
```

---

### Error: "No module named 'langchain'"

**Solution:** Dependencies not installed
```powershell
# Ensure venv is activated (check for (venv) in prompt)
# Then reinstall:
pip install -r requirements.txt
```

---

### Error: "Mistral model not found"

**Solution:** Ollama model not downloaded
```powershell
ollama pull mistral
# Wait for ~4GB download to complete
```

---

## 🎯 Next Steps

1. **Agent running?** ✅ Congratulations!
2. **Check logs:** `Get-Content logs/agent.log` to see activity
3. **Insert test error** to see analysis:
   ```powershell
   psql -U postgres -h localhost -d logs_db -c "
   INSERT INTO logs_lambda (type, err_type, function, file, messages) 
   VALUES ('ERROR', 'TestError', 'test_func', 'test.py', 'Test message');"
   ```
4. **Watch agent process it:** View logs to see error analysis
5. **Configure settings** in `.env` for your needs
6. **For production:** See [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)

---

## 📚 Additional Resources

- **[README.md](README.md)** - Full project documentation
- **[QUICKSTART.md](QUICKSTART.md)** - 5-minute quick start
- **[FIRST_RUN_GUIDE.md](FIRST_RUN_GUIDE.md)** - First-run catch-up configuration
- **[DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)** - AWS production deployment

---

## 💡 Pro Tips

### Keep Agent Running in Background

Run agent in new terminal window and minimize it:
```powershell
# Terminal 1: Run agent
python src\main.py

# Terminal 2: Monitor logs
Get-Content logs/agent.log -Wait
```

### Use Batch File for Easy Startup

Double-click `run_agent.bat` to start agent (no PowerShell needed):
```batch
run_agent.bat  # Already included in project root
```

### Run as Windows Service

For persistent background running, see [README.md → Running the Agent](README.md#%EF%B8%8F-running-the-agent)

---

## ✨ Success Criteria

Your setup is complete when:

✅ `(venv)` appears in PowerShell prompt  
✅ `pip list` shows all packages installed  
✅ `.env` file configured with valid credentials  
✅ `psql -U postgres ...` connects successfully  
✅ `curl http://localhost:11434/api/tags` returns models  
✅ `python src/main.py` starts without errors  
✅ Logs show "Starting monitoring cycle"  
✅ Database tasks table gets new records  

---

## 🎉 You're All Set!

Your autonomous error monitoring agent is now running locally. 

**Start monitoring errors:**
```powershell
python src\main.py
```

**Happy coding! 🚀**

---

## 📞 Need Help?

1. Check troubleshooting section above
2. Review detailed logs: `Get-Content logs/agent.log`
3. See full documentation in [README.md](README.md)
4. Test setup: `python test_agent.py`
