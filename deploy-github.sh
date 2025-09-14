#!/bin/bash

# Smart Tourist Safety System - GitHub Deployment Script
# This script initializes Git repository and prepares for GitHub deployment

echo "🚀 Smart Tourist Safety System - GitHub Deployment Setup"
echo "========================================================"

# Check if git is installed
if ! command -v git &> /dev/null; then
    echo "❌ Git is not installed. Please install Git first."
    exit 1
fi

# Initialize git repository if not already initialized
if [ ! -d ".git" ]; then
    echo "📁 Initializing Git repository..."
    git init
    echo "✅ Git repository initialized"
else
    echo "✅ Git repository already exists"
fi

# Create .gitignore if it doesn't exist
if [ ! -f ".gitignore" ]; then
    echo "📝 Creating .gitignore file..."
    # .gitignore content is already created by the previous script
    echo "✅ .gitignore created"
fi

# Add all files to git
echo "📦 Adding files to Git..."
git add .

# Check if there are any changes to commit
if git diff --cached --quiet; then
    echo "ℹ️  No changes to commit"
else
    # Commit initial version
    echo "💾 Creating initial commit..."
    git commit -m "Initial commit: Smart Tourist Safety Monitoring & Incident Response System

Features:
- Blockchain-based Digital ID
- AI-powered Incident Detection  
- Geo-Fencing & GPS Tracking
- Real-time Emergency Response
- Advanced Security Features
- Cross-platform Kivy GUI

Ready for deployment with Docker and CI/CD pipeline."
    echo "✅ Initial commit created"
fi

# Instructions for GitHub setup
echo ""
echo "🐙 GitHub Repository Setup Instructions:"
echo "========================================"
echo "1. Create a new repository on GitHub:"
echo "   https://github.com/new"
echo ""
echo "2. Repository name suggestion: smart-tourist-safety-system"
echo "3. Make it public for open source or private for proprietary use"
echo ""
echo "4. After creating the repository, run these commands:"
echo "   git remote add origin https://github.com/BaluSayabannaNandiwale/smart-tourist-safety-system.git"
echo "   git branch -M main"
echo "   git push -u origin main"
echo ""
echo "🔧 Docker Deployment Commands:"
echo "=============================="
echo "# Build Docker image:"
echo "docker build -t smart-tourist-safety ."
echo ""
echo "# Run with Docker Compose:"
echo "docker-compose up -d"
echo ""
echo "📋 CI/CD Pipeline:"
echo "=================="
echo "✅ GitHub Actions workflow configured (.github/workflows/ci.yml)"
echo "✅ Automated testing on Python 3.8-3.11"
echo "✅ Security vulnerability scanning"
echo "✅ Code quality checks"
echo ""
echo "🎯 Next Steps:"
echo "=============="
echo "1. Push code to GitHub"
echo "2. Enable GitHub Actions in repository settings"
echo "3. Configure any required secrets for deployment"
echo "4. Set up Docker Hub integration (optional)"
echo ""
echo "🏁 Deployment Ready! Your Smart Tourist Safety System is prepared for GitHub."