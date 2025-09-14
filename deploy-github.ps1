# Smart Tourist Safety System - GitHub Deployment Script (PowerShell)
# This script initializes Git repository and prepares for GitHub deployment

Write-Host "🚀 Smart Tourist Safety System - GitHub Deployment Setup" -ForegroundColor Green
Write-Host "========================================================" -ForegroundColor Green

# Check if git is installed
try {
    git --version | Out-Null
    Write-Host "✅ Git is installed" -ForegroundColor Green
} catch {
    Write-Host "❌ Git is not installed. Please install Git first." -ForegroundColor Red
    Write-Host "Download from: https://git-scm.com/download/win" -ForegroundColor Yellow
    exit 1
}

# Initialize git repository if not already initialized
if (-not (Test-Path ".git")) {
    Write-Host "📁 Initializing Git repository..." -ForegroundColor Yellow
    git init
    Write-Host "✅ Git repository initialized" -ForegroundColor Green
} else {
    Write-Host "✅ Git repository already exists" -ForegroundColor Green
}

# Add all files to git
Write-Host "📦 Adding files to Git..." -ForegroundColor Yellow
git add .

# Check if there are any changes to commit
$changes = git diff --cached --name-only
if ($changes) {
    # Commit initial version
    Write-Host "💾 Creating initial commit..." -ForegroundColor Yellow
    $commitMessage = @"
Initial commit: Smart Tourist Safety Monitoring & Incident Response System

Features:
- Blockchain-based Digital ID
- AI-powered Incident Detection  
- Geo-Fencing & GPS Tracking
- Real-time Emergency Response
- Advanced Security Features
- Cross-platform Kivy GUI

Ready for deployment with Docker and CI/CD pipeline.
"@
    git commit -m $commitMessage
    Write-Host "✅ Initial commit created" -ForegroundColor Green
} else {
    Write-Host "ℹ️  No changes to commit" -ForegroundColor Blue
}

# Instructions for GitHub setup
Write-Host ""
Write-Host "🐙 GitHub Repository Setup Instructions:" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "1. Create a new repository on GitHub:"
Write-Host "   https://github.com/new" -ForegroundColor Yellow
Write-Host ""
Write-Host "2. Repository name suggestion: smart-tourist-safety-system"
Write-Host "3. Make it public for open source or private for proprietary use"
Write-Host ""
Write-Host "4. After creating the repository, run these commands:" -ForegroundColor Yellow
Write-Host "   git remote add origin https://github.com/BaluSayabannaNandiwale/smart-tourist-safety-system.git" -ForegroundColor White
Write-Host "   git branch -M main" -ForegroundColor White
Write-Host "   git push -u origin main" -ForegroundColor White
Write-Host ""

Write-Host "🔧 Docker Deployment Commands:" -ForegroundColor Cyan
Write-Host "==============================" -ForegroundColor Cyan
Write-Host "# Build Docker image:"
Write-Host "docker build -t smart-tourist-safety ." -ForegroundColor White
Write-Host ""
Write-Host "# Run with Docker Compose:"
Write-Host "docker-compose up -d" -ForegroundColor White
Write-Host ""

Write-Host "📋 CI/CD Pipeline:" -ForegroundColor Cyan
Write-Host "==================" -ForegroundColor Cyan
Write-Host "✅ GitHub Actions workflow configured (.github/workflows/ci.yml)" -ForegroundColor Green
Write-Host "✅ Automated testing on Python 3.8-3.11" -ForegroundColor Green
Write-Host "✅ Security vulnerability scanning" -ForegroundColor Green
Write-Host "✅ Code quality checks" -ForegroundColor Green
Write-Host ""

Write-Host "🎯 Next Steps:" -ForegroundColor Cyan
Write-Host "==============" -ForegroundColor Cyan
Write-Host "1. Push code to GitHub"
Write-Host "2. Enable GitHub Actions in repository settings"
Write-Host "3. Configure any required secrets for deployment"
Write-Host "4. Set up Docker Hub integration (optional)"
Write-Host ""

Write-Host "🏁 Deployment Ready! Your Smart Tourist Safety System is prepared for GitHub." -ForegroundColor Green

# Offer to open GitHub in browser
$openGitHub = Read-Host "Would you like to open GitHub to create a new repository? (y/n)"
if ($openGitHub -eq "y" -or $openGitHub -eq "Y") {
    Start-Process "https://github.com/new"
}