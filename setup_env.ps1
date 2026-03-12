Param(
    [string]$PythonVersion = "3.11"
)

Write-Host "==== AI_Investor environment setup ====" -ForegroundColor Cyan
Write-Host "Target Python version: $PythonVersion" -ForegroundColor Cyan

Set-Location -Path $PSScriptRoot

# 1. Check Python version
Write-Host "`n[1/4] Checking Python $PythonVersion ..." -ForegroundColor Yellow
try {
    $pyVersionOutput = & py -$PythonVersion --version 2>$null
    if (-not ($LASTEXITCODE -eq 0)) {
        throw "py -$PythonVersion is not available"
    }
    Write-Host "Found: $pyVersionOutput" -ForegroundColor Green
}
catch {
    Write-Host "Python $PythonVersion not detected." -ForegroundColor Red
    Write-Host "Please install Python $PythonVersion (64-bit) from https://www.python.org/downloads/ and check 'Add Python to PATH'." -ForegroundColor Red
    exit 1
}

# 2. Create virtual environment .venv
Write-Host "`n[2/4] Creating virtual environment .venv ..." -ForegroundColor Yellow
if (Test-Path ".venv") {
    Write-Host ".venv already exists, skipping creation." -ForegroundColor DarkYellow
} else {
    & py -$PythonVersion -m venv .venv
    if (-not ($LASTEXITCODE -eq 0)) {
        Write-Host "Failed to create virtual environment." -ForegroundColor Red
        exit 1
    }
}

# 3. Activate venv and install dependencies
Write-Host "`n[3/4] Activating venv and installing dependencies ..." -ForegroundColor Yellow
$venvPython = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
$venvPip    = Join-Path $PSScriptRoot ".venv\Scripts\pip.exe"

if (-not (Test-Path $venvPython)) {
    Write-Host "Venv Python not found: $venvPython" -ForegroundColor Red
    exit 1
}

& $venvPython -m pip install --upgrade pip
if (-not ($LASTEXITCODE -eq 0)) {
    Write-Host "Failed to upgrade pip." -ForegroundColor Red
    exit 1
}

Write-Host "Installing core deps: streamlit, yfinance, crewai, langchain_openai, python-dotenv ..." -ForegroundColor Yellow
& $venvPip install streamlit yfinance crewai langchain_openai python-dotenv
if (-not ($LASTEXITCODE -eq 0)) {
    Write-Host "Dependency installation failed, please check errors above." -ForegroundColor Red
    exit 1
}

# 4. Final message
Write-Host "`n[4/4] Done!" -ForegroundColor Green
Write-Host "Venv path: $($PSScriptRoot)\.venv" -ForegroundColor Green
Write-Host "`nNext time in this project, run:" -ForegroundColor Cyan
Write-Host "  .\.venv\Scripts\activate" -ForegroundColor Yellow
Write-Host "  streamlit run nvda_tracker.py" -ForegroundColor Yellow
