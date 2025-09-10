# PowerShell script to create and set up virtual environment for Brainiac

# Check if Python is available
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Host "Error: Python is not installed or not in PATH" -ForegroundColor Red
    exit 1
}

# Create virtual environment
Write-Host "Creating virtual environment..." -ForegroundColor Green
python -m venv .venv

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Green
& ".\.venv\Scripts\Activate.ps1"

# Upgrade pip
Write-Host "Upgrading pip..." -ForegroundColor Green
python -m pip install --upgrade pip

# Install requirements
if (Test-Path "requirements.txt") {
    Write-Host "Installing requirements from requirements.txt..." -ForegroundColor Green
    pip install -r requirements.txt
} else {
    Write-Host "Warning: requirements.txt not found" -ForegroundColor Yellow
}

# Verify installation
Write-Host "Verifying installation..." -ForegroundColor Green
python -c "import sys; print(f'Python {sys.version}')"

# Run validation if available
if (Test-Path "scripts\maintenance\validate_refactoring.py") {
    Write-Host "Running system validation..." -ForegroundColor Green
    python scripts\maintenance\validate_refactoring.py
} else {
    Write-Host "Validation script not found, skipping..." -ForegroundColor Yellow
}

Write-Host "Virtual environment setup complete!" -ForegroundColor Green
Write-Host "To activate manually, run: .\.venv\Scripts\Activate.ps1" -ForegroundColor Cyan