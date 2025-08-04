#!/bin/bash

# Git setup for LinkedIn Scraper Project

echo "🚀 Setting up Git repository for LinkedIn Scraper"
echo "================================================"

# Navigate to project directory
cd /Users/family_crawfords/projects/claude-mcp/linkedin-scraper

# Check if git is already initialized
if [ -d ".git" ]; then
    echo "📁 Git repository already exists"
    git status --short
else
    echo "📁 Initializing new Git repository..."
    git init
    echo "✅ Git repository initialized"
fi

# Check git configuration
echo "👤 Checking Git configuration..."
git_user=$(git config user.name 2>/dev/null || echo "Not set")
git_email=$(git config user.email 2>/dev/null || echo "Not set")

echo "   Name: $git_user"
echo "   Email: $git_email"

if [ "$git_user" = "Not set" ] || [ "$git_email" = "Not set" ]; then
    echo "⚠️  Git user configuration not set"
    echo "💡 Run these commands to set your Git identity:"
    echo "   git config user.name 'Your Name'"
    echo "   git config user.email 'your.email@example.com'"
    echo ""
    read -p "🤔 Set Git config now? Enter your name (or press Enter to skip): " user_name
    if [ ! -z "$user_name" ]; then
        read -p "📧 Enter your email: " user_email
        git config user.name "$user_name"
        git config user.email "$user_email"
        echo "✅ Git configuration set"
    fi
fi

# Show current status
echo ""
echo "📊 Current repository status:"
git status

echo ""
echo "📝 Files to be committed:"
git add --dry-run .

echo ""
echo "🎯 Ready to make initial commit!"
echo ""
echo "Next steps:"
echo "  1. Review the files above"
echo "  2. Run: git add ."
echo "  3. Run: git commit -m 'Initial commit: Complete LinkedIn Scraper setup'"
echo "  4. Optionally create a branch for debugging: git checkout -b debug/initial-setup"
