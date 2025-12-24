#!/bin/bash
# Script to create GitHub repository for Dibs project

echo "Setting up GitHub repository for Dibs..."

# Check if already authenticated
if gh auth status &>/dev/null; then
    echo "✓ Already authenticated with GitHub"
else
    echo "Please authenticate with GitHub CLI:"
    echo "Run: gh auth login"
    echo "Then run this script again."
    exit 1
fi

# Create the repository
echo "Creating GitHub repository 'Dibs'..."
gh repo create Dibs --public --source=. --remote=origin --push

if [ $? -eq 0 ]; then
    echo "✓ Repository created successfully!"
    echo "✓ Code pushed to GitHub"
    echo ""
    echo "Repository URL:"
    gh repo view --web
else
    echo "Repository might already exist or there was an error."
    echo "You can manually add the remote and push:"
    echo "  git remote add origin https://github.com/YOUR_USERNAME/Dibs.git"
    echo "  git push -u origin main"
fi

