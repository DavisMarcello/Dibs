#!/bin/bash
# Quick script to create GitHub repo - just needs one-time auth

echo "Creating GitHub repository 'Dibs'..."

# Try to create the repo
gh repo create Dibs --public --source=. --remote=origin --push

if [ $? -eq 0 ]; then
    echo "✅ Repository created and pushed successfully!"
    echo "🌐 View at: https://github.com/DavisMarcello/Dibs"
else
    echo ""
    echo "Need one-time authentication. Run this command:"
    echo "  gh auth login"
    echo ""
    echo "Then run this script again, or run:"
    echo "  gh repo create Dibs --public --source=. --remote=origin --push"
fi

