<# 
  Learning Path Engine – Batch Pipeline Runner
  Runs ETL → Features → Recommender
  Logs execution + exits on failure
#>

$ErrorActionPreference = "Stop"
$timestamp = Get-Date -Format "yyyy-MM-dd_HH-mm-ss"
$logDir = "logs"
$logFile = "$logDir\pipeline_$timestamp.log"

if (!(Test-Path $logDir)) {
    New-Item -ItemType Directory -Path $logDir | Out-Null
}

function Log {
    param($msg)
    $time = Get-Date -Format "HH:mm:ss"
    $entry = "[$time] $msg"
    Write-Host $entry
    Add-Content -Path $logFile -Value $entry
}

Log " Starting Learning Path Engine batch pipeline"
Log "Project path: $(Get-Location)"

# ---------- ENVIRONMENT CHECKS ----------

if (!(Test-Path "env")) {
    Log " Virtual environment not found. Create one first:"
    Log "python -m venv env"
    exit 1
}

Log " Virtual environment detected"

Log "Activating virtual environment..."
& .\env\Scripts\Activate.ps1

Log "Python: $(python --version)"

# ---------- DATASET CHECK ----------

if (!(Test-Path "data\raw\Student_Performance.csv")) {
    Log " Dataset missing at data/raw/Student_Performance.csv"
    Log "Download via Kaggle before running."
    exit 1
}

Log " Kaggle dataset found"

# ---------- RUN ETL ----------
Log " Running ETL pipeline..."
try {
    python pipelines\etl.py
    Log " ETL completed"
}
catch {
    Log " ETL failed"
    Log $_
    exit 1
}

# ---------- RUN FEATURE ENGINEERING ----------
Log " Building Gold-layer features..."
try {
    python pipelines\features.py
    Log " Feature generation completed"
}
catch {
    Log " Feature engineering failed"
    Log $_
    exit 1
}

# ---------- RUN RECOMMENDER ----------
Log "🤖 Generating recommendations..."
try {
    python pipelines\recommender.py
    Log " Recommendations generated"
}
catch {
    Log " Recommender failed"
    Log $_
    exit 1
}

Log "Pipeline finished successfully!"
Log "Log saved to: $logFile"
