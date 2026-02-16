# Autonomous Error Agent - Windows Setup Script
# This script automates the entire setup process for Windows

param(
    [switch]$SkipOllama = $false,
    [switch]$SkipDependencies = $false
)

$ErrorActionPreference = "Stop"
$WarningPreference = "Continue"

function Write-Header {
    param([string]$Message)
    Write-Host ""
    Write-Host "╔════════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
    Write-Host "║ $($Message.PadRight(62)) ║" -ForegroundColor Cyan
    Write-Host "╚════════════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
    Write-Host ""
}

function Write-Success {
    param([string]$Message)
    Write-Host "✓ $Message" -ForegroundColor Green
}

function Write-Error-Custom {
    param([string]$Message)
    Write-Host "✗ $Message" -ForegroundColor Red
}

function Write-Info {
    param([string]$Message)
    Write-Host "ℹ $Message" -ForegroundColor Yellow
}

function Check-Command {
    param([string]$Command)
    try {
        if (Get-Command $Command -ErrorAction Stop) {
            return $true
        }
    } catch {
        return $false
    }
}

# Start setup
Write-Header "Autonomous Error Monitoring Agent - Windows Setup"

# 1. Check prerequisites
Write-Header "1. Checking Prerequisites"

# Python
if (Check-Command "python") {
    $pythonVersion = python --version 2>&1
    Write-Success "Python installed: $pythonVersion"
} else {
    Write-Error-Custom "Python not found. Please install Python 3.11+ from https://python.org"
    exit 1
}

# PostgreSQL
Write-Info "Checking PostgreSQL..."
try {
    $result = psql --version 2>&1
    Write-Success "PostgreSQL CLI found: $result"
} catch {
    Write-Info "PostgreSQL CLI not in PATH, but that's okay if you have psql in your PATH"
}

# Git (optional)
if (Check-Command "git") {
    Write-Success "Git found"
} else {
    Write-Info "Git not found (optional, but recommended)"
}

# 2. Setup Python virtual environment
Write-Header "2. Setting Up Python Virtual Environment"

if (Test-Path "venv") {
    Write-Info "Virtual environment already exists"
} else {
    Write-Info "Creating virtual environment..."
    python -m venv venv
    Write-Success "Virtual environment created"
}

Write-Info "Activating virtual environment..."
& .\venv\Scripts\Activate.ps1
Write-Success "Virtual environment activated"

# 3. Upgrade pip
Write-Header "3. Upgrading pip"
Write-Info "This may take a moment..."
python -m pip install --upgrade pip -q
Write-Success "pip upgraded"

# 4. Install Python dependencies
if (-not $SkipDependencies) {
    Write-Header "4. Installing Python Dependencies"
    Write-Info "Installing packages from requirements.txt..."
    pip install -r requirements.txt -q
    Write-Success "All Python dependencies installed"
} else {
    Write-Info "Skipping dependency installation (--SkipDependencies flag set)"
}

# 5. Ollama setup
if (-not $SkipOllama) {
    Write-Header "5. Ollama and Model Setup"
    
    if (Check-Command "ollama") {
        Write-Success "Ollama found"
        
        # Check if Ollama service is running
        Write-Info "Checking if Ollama is running..."
        try {
            $response = Invoke-WebRequest -Uri "http://localhost:11434/api/tags" -TimeoutSec 3 -ErrorAction Stop
            Write-Success "Ollama service is running"
            
            # Check if Mistral model is available
            Write-Info "Checking for Mistral model..."
            $models = $response.Content | ConvertFrom-Json
            if ($models.models | Where-Object { $_.name -like "*mistral*" }) {
                Write-Success "Mistral model already installed"
            } else {
                Write-Info "Pulling Mistral model (this may take 5-10 minutes, ~4GB)..."
                ollama pull mistral
                Write-Success "Mistral model installed"
            }
        } catch {
            Write-Error-Custom "Ollama service is not running!"
            Write-Info "Please start Ollama:"
            Write-Info "  1. Search for 'Ollama' in Start Menu and launch it"
            Write-Info "  2. Or run: ollama serve"
            Write-Info "Then re-run this setup script"
            exit 1
        }
    } else {
        Write-Error-Custom "Ollama not found. Installing Ollama..."
        Write-Info "Download from: https://ollama.ai/download"
        Write-Info "Run the installer and restart your system"
        Write-Info "Then re-run this setup script"
        exit 1
    }
} else {
    Write-Info "Skipping Ollama setup (--SkipOllama flag set)"
}

# 6. Setup environment file
Write-Header "6. Environment Configuration"

if (Test-Path ".env") {
    Write-Info ".env file already exists"
} else {
    Write-Info "Creating .env from template..."
    Copy-Item .env.example .env
    Write-Success ".env file created"
    Write-Info "Please edit .env with your database credentials"
}

# 7. Database setup
Write-Header "7. Database Setup"

Write-Info "Verifying database connection..."
try {
    $testConn = psql -U postgres -h localhost -d logs_db -c "SELECT version();" 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Success "Database connection successful"
        
        Write-Info "Initializing database schema..."
        psql -U postgres -h localhost -d logs_db -f sql/init_tables.sql 2>&1 | Out-Null
        Write-Success "Database schema initialized"
    } else {
        Write-Error-Custom "Cannot connect to PostgreSQL"
        Write-Info "Ensure PostgreSQL is running and update .env with correct credentials"
    }
} catch {
    Write-Error-Custom "Could not verify database: $_"
}

# 8. Test setup
Write-Header "8. Testing Setup"

Write-Info "Testing agent with single cycle..."
try {
    python test_agent.py
    Write-Success "Test cycle completed successfully!"
} catch {
    Write-Error-Custom "Test failed: $_"
}

# 9. Completion
Write-Header "Setup Complete! 🎉"

Write-Success "Your autonomous error agent is ready to run!"
Write-Host ""
Write-Host "NEXT STEPS:" -ForegroundColor Cyan
Write-Host ""
Write-Host "1. Start the agent:" -ForegroundColor White
Write-Host "   python src\main.py" -ForegroundColor Yellow
Write-Host ""
Write-Host "2. In a new PowerShell window, start Ollama if not already running:" -ForegroundColor White
Write-Host "   ollama serve" -ForegroundColor Yellow
Write-Host ""
Write-Host "3. Keep the agent running in production:" -ForegroundColor White
Write-Host "   Use Windows Task Scheduler or NSSM (see README.md)" -ForegroundColor Yellow
Write-Host ""
Write-Host "DOCUMENTATION:" -ForegroundColor Cyan
Write-Host "   Read README.md for detailed configuration and troubleshooting" -ForegroundColor White
Write-Host ""
