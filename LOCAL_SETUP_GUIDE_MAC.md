# Qualix Local Development Setup Guide for Mac

This guide provides comprehensive instructions for setting up and running the Qualix QA platform locally on macOS.

## 📋 Table of Contents

1. [Prerequisites](#prerequisites)
2. [Database Setup (MongoDB)](#database-setup-mongodb)
3. [Firebase Configuration](#firebase-configuration)
4. [Backend Setup](#backend-setup)
5. [Frontend Setup](#frontend-setup)
6. [Ollama Setup (AI Features)](#ollama-setup-ai-features)
7. [Running the Application](#running-the-application)
8. [Testing the Setup](#testing-the-setup)
9. [Common Issues & Troubleshooting](#common-issues--troubleshooting)
10. [Project Architecture Overview](#project-architecture-overview)

## 🔧 Prerequisites

### Required Software

1. **Homebrew** (Package manager for macOS)
   ```bash
   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
   ```

2. **Python 3.9+**
   ```bash
   brew install python@3.11
   # Verify installation
   python3 --version
   ```

3. **Node.js 18+** (for frontend)
   ```bash
   brew install node
   # Verify installation
   node --version
   npm --version
   ```

4. **Git**
   ```bash
   brew install git
   ```

### Optional but Recommended

- **Visual Studio Code**: `brew install --cask visual-studio-code`
- **Postman**: `brew install --cask postman` (for API testing)

## 🗄️ Database Setup (MongoDB)

### Option 1: Local MongoDB (Recommended for Development)

1. **Install MongoDB Community Edition**
   ```bash
   brew tap mongodb/brew
   brew install mongodb-community
   ```

2. **Start MongoDB Service**
   ```bash
   # Start MongoDB (will run in background)
   brew services start mongodb/brew/mongodb-community
   
   # Verify MongoDB is running
   brew services list | grep mongodb
   ```

3. **Create Data Directory** (if needed)
   ```bash
   sudo mkdir -p /usr/local/var/mongodb
   sudo chown $(whoami) /usr/local/var/mongodb
   ```

4. **Test Connection**
   ```bash
   # Install MongoDB shell
   brew install mongosh
   
   # Connect to MongoDB
   mongosh mongodb://localhost:27017
   
   # In MongoDB shell, test basic commands
   show dbs
   exit
   ```

### Option 2: MongoDB Atlas (Cloud)

If you prefer using MongoDB Atlas:

1. Sign up at [MongoDB Atlas](https://www.mongodb.com/atlas)
2. Create a free cluster
3. Whitelist your IP address (0.0.0.0/0 for development)
4. Create database user credentials
5. Get connection string and update backend `.env` file

## 🔐 Firebase Configuration

Qualix uses Firebase for authentication. You'll need to set up Firebase credentials:

### 1. Firebase Project Setup

You have two options:

#### Option A: Use Existing Firebase Project (if you have access)
- The project uses Firebase project ID: `qualix-app-54546`
- You'll need the service account JSON file

#### Option B: Create New Firebase Project
1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Create new project
3. Enable Authentication
4. Enable Email/Password provider
5. Generate service account key

### 2. Service Account Setup

1. **Generate Service Account Key**
   - Go to Project Settings → Service Accounts
   - Click "Generate new private key"
   - Save the JSON file as `qualix-firebase-service-account.json`

2. **Place Service Account File**
   ```bash
   mkdir -p backend/app/firebase
   # Copy your service account JSON file to:
   # backend/app/firebase/qualix-firebase-service-account.json
   ```

## 🚀 Backend Setup

### 1. Navigate to Backend Directory
```bash
cd backend
```

### 2. Create Python Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Configuration

Create or update the `.env` file in the `backend` directory:

```bash
# Copy example or create new .env file
cp .env.example .env  # if exists, otherwise create new file
```

Edit `backend/.env` with your configuration:

```env
# Firebase Authentication
FIREBASE_PROJECT_ID=your-firebase-project-id
GOOGLE_APPLICATION_CREDENTIALS=/path/to/your/qualix-firebase-service-account.json

# Database Configuration
MONGODB_CONNECTION_STRING=mongodb://localhost:27017
DB_NAME=qualix

# Application Configuration
LOG_LEVEL=INFO
DEV_DEFAULT_TENANT_SLUG=superadmin

# Domain Configuration
LOCAL_BASE_DOMAIN=127.0.0.1.nip.io
PROD_BASE_DOMAIN=qualix.com

# Frontend Configuration
FRONTEND_PROTOCOL=http
FRONTEND_PORT=3000

# CORS Configuration
CORS_ALLOW_ALL=true

# Integration Security
INTEGRATION_SECRET_KEY=your-secret-key-for-encryption
```

### 5. Update Start Script

Update the `start_backend.sh` script to use your service account path:

```bash
#!/bin/bash

# Set Firebase credentials (UPDATE THIS PATH)
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/your/backend/app/firebase/qualix-firebase-service-account.json"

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

# Start uvicorn
python3 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 6. Make Script Executable
```bash
chmod +x start_backend.sh
```

## 💻 Frontend Setup

### 1. Navigate to Frontend Directory
```bash
cd ../frontend  # from backend directory
# or
cd frontend     # from project root
```

### 2. Install Dependencies
```bash
npm install
```

### 3. Environment Configuration

Create or update `.env.local` in the `frontend` directory:

```env
# Firebase Configuration (replace with your Firebase config)
REACT_APP_FIREBASE_API_KEY=your-firebase-api-key
REACT_APP_FIREBASE_AUTH_DOMAIN=your-project-id.firebaseapp.com
REACT_APP_FIREBASE_PROJECT_ID=your-firebase-project-id
REACT_APP_FIREBASE_STORAGE_BUCKET=your-project-id.appspot.com
REACT_APP_FIREBASE_MESSAGING_SENDER_ID=your-sender-id
REACT_APP_FIREBASE_APP_ID=your-app-id

# Development Configuration
REACT_APP_USE_FIREBASE_EMULATOR=false
REACT_APP_API_BASE_URL=http://localhost:8000
```

To get Firebase configuration:
1. Go to Firebase Console → Project Settings
2. Scroll to "Your apps" section
3. Click on web app or create one
4. Copy the configuration values

## 🤖 Ollama Setup (AI Features)

Qualix uses Ollama for local LLM-powered test case generation.

### 1. Install Ollama
```bash
brew install ollama
```

### 2. Start Ollama Service
```bash
# Start Ollama in background
ollama serve
```

### 3. Pull Required Models
Open a new terminal and run:

```bash
# Pull lightweight models for testing
ollama pull gemma:2b
ollama pull llama2:7b

# Verify models are installed
ollama list
```

### 4. Test Ollama
```bash
# Test with a simple prompt
ollama run gemma:2b "Write a test case for user login"
```

## 🏃‍♂️ Running the Application

### 1. Start Services in Order

#### Terminal 1: Start MongoDB (if not using service)
```bash
mongod --config /usr/local/etc/mongod.conf
```

#### Terminal 2: Start Ollama
```bash
ollama serve
```

#### Terminal 3: Start Backend
```bash
cd backend
source venv/bin/activate
./start_backend.sh
```

#### Terminal 4: Start Frontend
```bash
cd frontend
npm start
```

### 2. Verify Services

- **Backend**: http://localhost:8000
  - API docs: http://localhost:8000/docs
- **Frontend**: http://localhost:3000
- **MongoDB**: mongodb://localhost:27017
- **Ollama**: http://localhost:11434

## 🧪 Testing the Setup

### 1. Backend API Test
```bash
# Test backend health
curl http://localhost:8000/health

# Test MongoDB connection
curl http://localhost:8000/api/v1/test/mongo-connection
```

### 2. Frontend Test
1. Open http://localhost:3000
2. You should see the Qualix login page
3. Try to register a new user

### 3. Database Verification
```bash
# Connect to MongoDB
mongosh mongodb://localhost:27017

# List databases
show dbs

# Select qualix database
use qualix

# List collections
show collections
```

### 4. Ollama Integration Test
```bash
# Test Ollama API directly
curl -X POST http://localhost:11434/api/generate \
  -H "Content-Type: application/json" \
  -d '{"model": "gemma:2b", "prompt": "Write a test case", "stream": false}'
```

## 🔧 Common Issues & Troubleshooting

### MongoDB Issues

**Issue: MongoDB won't start**
```bash
# Check if port 27017 is in use
lsof -i :27017

# Kill existing MongoDB processes
sudo pkill -f mongod

# Restart MongoDB service
brew services restart mongodb/brew/mongodb-community
```

**Issue: Permission denied for data directory**
```bash
# Fix permissions
sudo chown -R $(whoami) /usr/local/var/mongodb
sudo chown -R $(whoami) /usr/local/var/log/mongodb
```

### Firebase Issues

**Issue: Service account file not found**
- Verify the path in `GOOGLE_APPLICATION_CREDENTIALS`
- Ensure the JSON file exists and is readable
- Check file permissions: `chmod 644 your-service-account.json`

**Issue: Firebase authentication errors**
- Verify Firebase project ID matches your configuration
- Check that Authentication is enabled in Firebase Console
- Ensure Email/Password provider is enabled

### Python/Backend Issues

**Issue: Module not found errors**
```bash
# Ensure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt

# Check Python path
which python3
```

**Issue: Port 8000 already in use**
```bash
# Find and kill process using port 8000
lsof -i :8000
kill -9 <PID>
```

### Frontend Issues

**Issue: npm install fails**
```bash
# Clear npm cache
npm cache clean --force

# Delete node_modules and reinstall
rm -rf node_modules package-lock.json
npm install
```

**Issue: Port 3000 already in use**
```bash
# Find and kill process using port 3000
lsof -i :3000
kill -9 <PID>

# Or run on different port
PORT=3001 npm start
```

### Ollama Issues

**Issue: Ollama connection refused**
```bash
# Check if Ollama is running
ps aux | grep ollama

# Restart Ollama
pkill ollama
ollama serve
```

**Issue: Models not found**
```bash
# List available models
ollama list

# Pull missing models
ollama pull gemma:2b
```

## 📚 Project Architecture Overview

### Multi-Tenant Architecture
- **Database-per-tenant**: Each tenant has its own MongoDB database
- **Subdomain routing**: Tenants accessed via subdomains (tenant1.qualix.com)
- **Shared authentication**: Centralized login portal

### Tech Stack
- **Backend**: FastAPI (Python 3.11+)
- **Frontend**: React 18+ with TypeScript
- **Database**: MongoDB
- **Authentication**: Firebase Auth
- **AI Engine**: Ollama (Local LLM)
- **UI Framework**: Ant Design Pro

### Key Features
- AI-powered test case generation
- Project management with user stories
- Role-based access control (RBAC)
- Multi-tenant support
- Analytics dashboard
- Approval workflows

## 🎯 Next Steps

After successful setup:

1. **Create a super admin user** through the registration flow
2. **Set up your first tenant** via the admin panel
3. **Create a project** and add user stories
4. **Test AI generation** by generating test cases from user stories
5. **Explore the dashboard** and analytics features

## 📞 Getting Help

- Check the main `README.md` for additional documentation
- Review the API documentation at http://localhost:8000/docs
- Check Firebase Console for authentication issues
- Monitor backend logs for detailed error messages

---

**Happy Coding! 🚀**

For questions or issues, refer to the project documentation or reach out to the development team.
