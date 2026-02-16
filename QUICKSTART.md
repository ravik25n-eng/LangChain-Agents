# QUICKSTART GUIDE - Get Started in 5 Minutes

## ✅ Prerequisites Checklist

Before starting, make sure you have:
- [ ] Windows 10/11
- [ ] Python 3.11+ installed
- [ ] PostgreSQL running (already running per your setup)
- [ ] 16GB+ RAM (8GB minimum)
- [ ] 50GB+ free disk space (for LLM model)
- [ ] VS Code (you have this)

---

## 🚀 5-Minute Quick Start

### Step 1: Install Ollama (5 minutes)

1. Download Ollama from https://ollama.ai/download
2. Run the installer `.exe`
3. Restart your PC
4. Open PowerShell and verify:
   ```powershell
   ollama pull mistral
   # Wait for download (~4GB)
   ```

### Step 2: Run Setup Script (2-3 minutes)

```powershell
# Open PowerShell in project directory
cd d:\Models\LangChain-Agents

# Run setup script
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\setup.ps1
```

This will:
- ✓ Create virtual environment
- ✓ Install all dependencies
- ✓ Configure `.env` file
- ✓ Initialize database
- ✓ Run a test cycle

### Step 3: Run the Agent (1 minute)

```powershell
# Option A: Using batch file (easiest)
.\run_agent.bat

# Option B: Manual
.\venv\Scripts\Activate.ps1
python src\main.py
```

**Expected Output:**
```
╔══════════════════════════════════════════════════════════════╗
║   Autonomous Error Monitoring Agent - LangChain Edition     ║
╚══════════════════════════════════════════════════════════════╝

[INFO] Starting Autonomous Error Monitoring Agent...
[INFO] [Iteration 1] Starting monitoring cycle...
```

---

## 📊 What's Happening?

Your agent is now:

1. **Every 30 seconds**: Polling PostgreSQL for new ERROR entries
2. **For each error**: 
   - Checks if similar error was analyzed before
   - Sends error details to Ollama LLM
   - LLM analyzes and returns JSON analysis
   - Creates task record in database
3. **Continuously**: Logs all activity to `logs/agent.log`

---

## 🔍 Verify It's Working

### In Agent Console:
Look for messages like:
```
Found 5 new errors to process
Processing error 1/5: log_id=12345, type=ConnectionError
Task created successfully: task_id=789, priority=high
```

### Check Database:
```powershell
psql -U postgres -h localhost -d logs_db

# Count tasks created
SELECT COUNT(*) FROM tasks WHERE status='analyzed';

# View recent tasks
SELECT task_id, log_id, priority, status FROM tasks ORDER BY created_at DESC LIMIT 5;
```

### Check Logs:
```powershell
Get-Content logs/agent.log -Tail 30
```

---

## ⚙️ Configuration File

Edit `.env` for your specific setup:

```env
# Database (update if not default)
DB_HOST=localhost
DB_PORT=5432
DB_NAME=logs_db
DB_USER=postgres
DB_PASSWORD=postgres

# Polling interval (in seconds)
POLL_INTERVAL=30  # Check every 30s

# Batch size (errors per cycle)
BATCH_SIZE=10     # Process up to 10 errors at once

# LLM Model
LLM_MODEL=mistral  # GPU: 7B model, fast
# Alternatives: llama2, neural-chat
```

---

## 🛑 Troubleshooting Quick Fixes

### Agent won't start: "Cannot connect to database"
```powershell
# Verify PostgreSQL is running
Start-Service PostgreSQL-x64-15

# Test connection
psql -U postgres -h localhost
```

### Agent won't start: "Cannot connect to Ollama"
```powershell
# In a new PowerShell window, start Ollama
ollama serve

# Test connection
curl http://localhost:11434/api/tags
```

### Agent starts but no tasks created
```powershell
# Manually insert test error
psql -U postgres -h localhost -d logs_db -c "
INSERT INTO logs_lambda (type, err_type, function, file) 
VALUES ('ERROR', 'TestError', 'test_function', 'test.py');
"

# Run test agent cycle
python test_agent.py
```

---

## 📚 Next: Advanced Configuration

See `README.md` for:
- Detailed configuration options
- Best practices & improvements
- AWS deployment guide
- Monitoring & observability setup
- Production hardening

---

## 💡 Pro Tips

1. **Keep Ollama running**
   ```powershell
   # Add to startup (Task Scheduler or run at boot)
   # Ollama starts automatically after Windows restart
   ```

2. **Monitor agent health**
   ```powershell
   # Watch logs in real-time
   Get-Content logs/agent.log -Wait
   ```

3. **Adjust for your workload**
   - High error volume: Increase `BATCH_SIZE` to 20-50
   - Limited RAM: Use `neural-chat` model instead of mistral
   - Development: Set `POLL_INTERVAL=10` for faster feedback

4. **Keep it running**
   - See README.md for NSSM or Task Scheduler setup
   - Or just a simple batch file shortcut on Desktop

---

## 🎯 Success Metrics

You'll know it's working when:

✅ Agent console shows "Iteration X" messages  
✅ `logs/agent.log` shows analysis results  
✅ Database has tasks with `status='analyzed'`  
✅ No errors in console (info/debug logs are normal)  
✅ Agent processes new errors within 30 seconds  

---

**Need help?** See README.md → Troubleshooting section
