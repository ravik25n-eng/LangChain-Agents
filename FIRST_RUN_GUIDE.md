# First Run Configuration Guide

## Overview

On the **first startup**, the agent now automatically picks up the last 10 errors from your database to continue the workflow without requiring manual intervention.

This ensures that:
- ✅ Existing unprocessed errors are analyzed on first run
- ✅ Your agent "catches up" with the error backlog
- ✅ Workflow continues smoothly from first deployment
- ✅ No errors are missed during initial startup

---

## How It Works

### First Run Behavior

When the agent starts for the **first time**:

1. **Detects First Run**: Agent tracks if this is the initial cycle
2. **Fetches Maximum Errors**: Uses `INITIAL_BATCH_SIZE` instead of `BATCH_SIZE`
3. **Processes All**: Analyzes and creates tasks for all fetched errors
4. **Switches to Normal**: After first cycle, uses regular `BATCH_SIZE` for subsequent runs

### Flow Diagram

```
Agent Start
    ↓
First Run? → YES → Use INITIAL_BATCH_SIZE (default: 10)
    ↓             Fetch up to 10 errors
    NO → Use BATCH_SIZE (default: 10)
    ↓
Process All Errors
    ↓
Create Tasks
    ↓
Continue Polling (every 30s)
```

---

## Configuration

### Default Settings

In `.env` file (already configured):

```env
# Normal operation - process 10 errors per cycle
BATCH_SIZE=10

# First run only - process 10 errors on startup
INITIAL_BATCH_SIZE=10
```

### Customize for Your Needs

**If you have 50 existing errors to catch up:**

```env
INITIAL_BATCH_SIZE=50
BATCH_SIZE=10
```

**If you want to catch up slowly:**

```env
INITIAL_BATCH_SIZE=5
BATCH_SIZE=5
```

**If you want unlimited first-run catch-up (process all existing errors):**

```env
INITIAL_BATCH_SIZE=999  # Or any large number
BATCH_SIZE=10
```

---

## Usage Examples

### Example 1: Default Behavior (10 Errors First Run)

**Console Output:**
```
[INFO] Starting Autonomous Error Monitoring Agent...
[INFO] [Iteration 1] Starting monitoring cycle...
[INFO] First run detected - fetching up to 10 errors to catch up
[INFO] Found 8 new errors to process
[INFO] Processing error 1/8: log_id=12345, type=ConnectionError
[INFO] Task created successfully: task_id=789, priority=high
...
[INFO] [Iteration 2] Starting monitoring cycle...
[INFO] Found 3 new errors to process  # Normal batch size
```

### Example 2: Process All Existing Errors First Run

1. **Edit `.env`:**
   ```env
   INITIAL_BATCH_SIZE=999
   BATCH_SIZE=10
   ```

2. **Start agent:**
   ```powershell
   python src\main.py
   ```

3. **Console shows:**
   ```
   [INFO] First run detected - fetching up to 999 errors to catch up
   [INFO] Found 45 new errors to process  # All existing errors
   [INFO] Processing error 1/45: ...
   ...
   [INFO] Processing error 45/45: ...
   ```

### Example 3: Fresh Start (No Catch-Up)

1. **Edit `.env`:**
   ```env
   INITIAL_BATCH_SIZE=0  # Don't process old errors
   BATCH_SIZE=10
   ```

2. **Start agent:**
   ```powershell
   python src\main.py
   ```

3. **Only new errors after startup are processed**

---

## When to Adjust

### Increase `INITIAL_BATCH_SIZE` if:
- You have a backlog of existing errors (unprocessed)
- First deployment to catch up immediately
- You want all historical errors analyzed
- Database has weeks/months of unprocessed errors

### Keep Default (10) if:
- Normal production operation
- Database is regularly cleared
- Errors are already being processed
- Want gradual catch-up

### Decrease `INITIAL_BATCH_SIZE` if:
- Limited RAM/CPU on first run
- LLM processing is slow
- Want staged catchup over multiple runs
- Testing purposes

---

## Verification

### Check if First Run Was Executed

**In logs:**
```bash
Get-Content logs/agent.log | Select-String "First run detected"
```

**Expected output:**
```
[INFO] First run detected - fetching up to 10 errors to catch up
```

**Check tasks created:**
```powershell
psql -U postgres -h localhost -d logs_db -c "SELECT COUNT(*) FROM tasks;"
```

### Monitor Real-Time

```powershell
# Watch agent processing first run
Get-Content logs/agent.log -Wait
```

You'll see:
1. "First run detected" message
2. All errors being processed
3. Tasks being created

---

## Database Query to Check Existing Errors

**Before first run:**

```sql
-- Check unprocessed errors
SELECT COUNT(*) as unprocessed_errors
FROM logs_lambda ll
WHERE ll.type = 'ERROR'
  AND NOT EXISTS (
    SELECT 1 FROM tasks t WHERE t.log_id = ll.log_id
  );

-- Result: 42 unprocessed errors
```

**After first run with `INITIAL_BATCH_SIZE=10`:**

```sql
-- Same query
SELECT COUNT(*) as unprocessed_errors
FROM logs_lambda ll
WHERE ll.type = 'ERROR'
  AND NOT EXISTS (
    SELECT 1 FROM tasks t WHERE t.log_id = ll.log_id
  );

-- Result: 32 (42 - 10 processed in first run)
```

---

## Advanced Configuration

### Track First Run Across Restarts

The agent tracks first run **per session** (resets on restart). If you want persistent tracking:

```python
# Add to agent.py for persistent first-run tracking
import json
from pathlib import Path

STATE_FILE = Path("agent_state.json")

def load_state(self):
    if STATE_FILE.exists():
        with open(STATE_FILE) as f:
            return json.load(f)
    return {"first_run": True}

def save_state(self):
    with open(STATE_FILE, 'w') as f:
        json.dump({"first_run": self.first_run}, f)

# Call in __init__ and shutdown
```

### Progressive Catch-Up

If you have 100 errors and want to process 10 per first run:

```env
# First deployment - process 10
INITIAL_BATCH_SIZE=10
BATCH_SIZE=5

# After several runs:
INITIAL_BATCH_SIZE=0  # Don't affect old errors anymore
BATCH_SIZE=10
```

---

## Troubleshooting

### Issue: First Run Didn't Process Expected Errors

**Check `.env` configuration:**
```powershell
Get-Content .env | Select-String "INITIAL_BATCH_SIZE"
```

**Verify database has errors:**
```powershell
psql -U postgres -d logs_db -c "SELECT COUNT(*) FROM logs_lambda WHERE type='ERROR';"
```

**Check if errors already have tasks:**
```powershell
psql -U postgres -d logs_db -c "
SELECT COUNT(*) as unprocessed
FROM logs_lambda 
WHERE NOT EXISTS (SELECT 1 FROM tasks WHERE tasks.log_id = logs_lambda.log_id);"
```

### Issue: Processing Takes Too Long on First Run

**Reduce initial batch size:**
```env
INITIAL_BATCH_SIZE=5  # Process fewer errors first
```

**Or increase LLM timeout:**
```env
LLM_TEMPERATURE=0.2  # Faster, more deterministic responses
```

### Issue: Want to Force First-Run Behavior Again

```powersh
# Delete agent state (if you add persistent tracking)
Remove-Item agent_state.json -ErrorAction SilentlyContinue

# Restart agent
python src\main.py
```

---

## Production Recommendations

### First-Time Production Deployment

```env
# Process errors gradually to not overwhelm infrastructure
INITIAL_BATCH_SIZE=20    # Catch up with up to 20 on first run
BATCH_SIZE=10            # Then process 10 per cycle normally
POLL_INTERVAL=30         # Give system time between cycles
LLM_TEMPERATURE=0.2      # More consistent LLM responses
```

### High-Volume Environment

```env
# Process in batches to stay performant
INITIAL_BATCH_SIZE=50    # Larger initial catch-up
BATCH_SIZE=20            # Process more per cycle
POLL_INTERVAL=60         # Longer between cycles for system recovery
```

### Low-Resource Environment

```env
# Gentle on system resources
INITIAL_BATCH_SIZE=3     # Minimal initial load
BATCH_SIZE=3             # Process few at a time
POLL_INTERVAL=120        # Longer intervals for recovery
```

---

## Example Deployment Sequence

### Scenario: Production Server with 200 Unprocessed Errors

**Day 1: Initial Deployment**
```env
INITIAL_BATCH_SIZE=50
BATCH_SIZE=10
```

**First 30 minutes:**
- Iteration 1: Process 50 errors
- Iteration 2: Process 10 errors
- Iteration 3: Process 10 errors
- ... and so on

**After 5 hours:**
- All 200 errors processed and analyzed
- Agent continues at 10/cycle normal rate

---

## Summary

| Setting | Default | Purpose | Adjustable |
|---------|---------|---------|-----------|
| `INITIAL_BATCH_SIZE` | 10 | Errors processed on first run only | ✅ Yes |
| `BATCH_SIZE` | 10 | Errors per cycle (normal operation) | ✅ Yes |
| `first_run` flag | True | Auto-set on startup, switches to False | ❌ Internal |

**Key Points:**
- ✅ First run automatically catches up with existing errors
- ✅ Default 10 errors can be customized
- ✅ Normal operation uses separate `BATCH_SIZE`
- ✅ Zero configuration needed (defaults work great)
- ✅ Perfect for POC and production deployments

---

## Next Steps

1. **Start the agent** (will automatically use `INITIAL_BATCH_SIZE`)
   ```powershell
   python src\main.py
   ```

2. **Monitor first run** (watch logs to see catch-up)
   ```powershell
   Get-Content logs/agent.log -Wait
   ```

3. **Verify tasks created**
   ```powershell
   psql -U postgres -d logs_db -c "SELECT COUNT(*), status FROM tasks GROUP BY status;"
   ```

4. **Adjust if needed** (modify `INITIAL_BATCH_SIZE` in `.env`)

5. **Deploy to production** (uses same configuration)

---

**Your agent is now ready to handle the initial error backlog automatically! 🚀**
