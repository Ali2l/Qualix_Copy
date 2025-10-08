#!/bin/bash

# Set Firebase credentials
export GOOGLE_APPLICATION_CREDENTIALS="/Users/alialkhowaiter/KiroProjects/Qualix/backend/app/firebase/qualix-app-54546-firebase-adminsdk-fbsvc-d352f14510.json"

echo "✅ GOOGLE_APPLICATION_CREDENTIALS set to:"
echo "   $GOOGLE_APPLICATION_CREDENTIALS"
echo ""

# Verify file exists
if [ -f "$GOOGLE_APPLICATION_CREDENTIALS" ]; then
    echo "✅ Service account file found"
else
    echo "❌ Service account file NOT found!"
    exit 1
fi

echo ""
echo "🚀 Starting Qualix Backend with Firebase enabled..."
echo ""

# Start uvicorn using python3 -m
python3 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
