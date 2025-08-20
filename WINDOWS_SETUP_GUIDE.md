# Qualix Windows Setup Guide

A comprehensive guide for setting up the Qualix multi-tenant QA platform on Windows PC.

## Overview

This guide walks you through installing and running Qualix on a Windows machine from scratch. Qualix is a modern QA platform that helps teams generate, manage, and approve test cases using AI with database-per-tenant isolation.

## Prerequisites Installation

### 1. Install Git for Windows

1. Download Git from: https://git-scm.com/download/win
2. Run the installer with default settings
3. Verify installation:
   ```cmd
   git --version
   ```

### 2. Install Python 3.11+

1. Download Python 3.11 or later from: https://www.python.org/downloads/windows/
2. **Important**: Check "Add Python to PATH" during installation
3. Select "Install for all users" (recommended)
4. Verify installation:
   ```cmd
   python --version
   pip --version
   ```

### 3. Install Node.js 18+

1. Download Node.js LTS from: https://nodejs.org/
2. Run the installer with default settings
3. Verify installation:
   ```cmd
   node --version
   npm --version
   ```

### 4. Install MongoDB Community Edition

#### Option A: MongoDB Community Server (Recommended)
1. Download from: https://www.mongodb.com/try/download/community
2. Choose "Windows x64" and "msi" package
3. Run the installer:
   - Choose "Complete" installation
   - Install as Windows Service (recommended)
   - Install MongoDB Compass (GUI tool)
4. Verify installation:
   ```cmd
   mongosh --version
   ```

#### Option B: MongoDB Atlas (Cloud)
- Sign up at: https://www.mongodb.com/cloud/atlas
- Create a free cluster
- Get connection string for later use

### 5. Install Docker Desktop

1. Download from: https://www.docker.com/products/docker-desktop/
2. Run the installer and restart your computer when prompted
3. Start Docker Desktop and ensure it's running
4. Verify installation:
   ```cmd
   docker --version
   docker-compose --version
   ```

**Important for Windows:**
- Enable WSL 2 integration when prompted
- Ensure virtualization is enabled in BIOS
- Docker Desktop must be running before starting Qualix services

### 6. Install Ollama (For AI Test Generation)

1. Download from: https://ollama.ai/download/windows
2. Run the installer
3. Open Command Prompt and verify:
   ```cmd
   ollama --version
   ```
4. Download the default model:
   ```cmd
   ollama pull llama2
   ```

### 7. Install Visual Studio Code (Optional but Recommended)

1. Download from: https://code.visualstudio.com/
2. Install recommended extensions:
   - Python
   - TypeScript and JavaScript Language Features
   - Thunder Client (API testing)
   - Docker (for container management)

## Project Setup

### 1. Clone the Repository

```cmd
# Clone the project
git clone <your-qualix-repo-url>
cd Qualix

# Verify project structure
dir
```

### 2. Backend Setup

#### Create Python Virtual Environment

```cmd
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment (Windows Command Prompt)
venv\Scripts\activate

# OR activate virtual environment (PowerShell)
venv\Scripts\Activate.ps1

# Verify activation (should show (venv) prefix)
```

#### Install Python Dependencies

```cmd
# Ensure virtual environment is activated
pip install --upgrade pip
pip install -r requirements.txt
```

#### Set Up Backend Environment Variables

```cmd
# Copy environment template
copy .env.example .env

# Edit .env file with your Firebase configuration
notepad .env
```

**Required Backend Environment Variables (.env):**
```env
# Firebase Configuration (from Firebase Console)
FIREBASE_PROJECT_ID=your-project-id
FIREBASE_PRIVATE_KEY_ID=your-private-key-id
FIREBASE_PRIVATE_KEY="-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n"
FIREBASE_CLIENT_EMAIL=your-service-account@your-project.iam.gserviceaccount.com
FIREBASE_CLIENT_ID=your-client-id
FIREBASE_AUTH_URI=https://accounts.google.com/o/oauth2/auth
FIREBASE_TOKEN_URI=https://oauth2.googleapis.com/token

# MongoDB Configuration
MONGODB_URI=mongodb://localhost:27017
# OR for MongoDB Atlas:
# MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net

# Development Settings
DEVELOPMENT_MODE=true
DEV_DEFAULT_TENANT_SLUG=demo
LOG_LEVEL=INFO
SKIP_AUTH=false

# Ollama Configuration (for AI test generation)
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama2
LLM_PROVIDER=ollama

# CORS Settings
CORS_ORIGINS=["http://localhost:3000","https://localhost:3000"]

# Tenant Configuration
TENANT_SLUG=demo
```

### 3. Frontend Setup

#### Open New Command Prompt Window

```cmd
# Navigate to frontend directory (from project root)
cd frontend

# Install Node.js dependencies
npm install
```

#### Set Up Frontend Environment Variables

```cmd
# Copy environment template
copy .env.example .env.local

# Edit .env.local file
notepad .env.local
```

**Required Frontend Environment Variables (.env.local):**
```env
# Firebase Web Configuration (from Firebase Console)
REACT_APP_FIREBASE_API_KEY=your-api-key
REACT_APP_FIREBASE_AUTH_DOMAIN=your-project.firebaseapp.com
REACT_APP_FIREBASE_PROJECT_ID=your-project-id
REACT_APP_FIREBASE_STORAGE_BUCKET=your-project.appspot.com
REACT_APP_FIREBASE_MESSAGING_SENDER_ID=123456789
REACT_APP_FIREBASE_APP_ID=1:123456789:web:abcdef123456

# API Configuration
REACT_APP_API_BASE_URL=http://localhost:8000
```

## Firebase Setup

### 1. Create Firebase Project

1. Go to https://console.firebase.google.com
2. Click "Add project"
3. Follow the setup wizard
4. Enable Authentication with Email/Password provider

### 2. Generate Service Account Key

1. In Firebase Console, go to Project Settings → Service accounts
2. Click "Generate new private key"
3. Download the JSON file
4. Extract the values for your backend `.env` file

### 3. Get Web App Configuration

1. In Firebase Console, go to Project Settings → General
2. Add a web app if you haven't already
3. Copy the configuration object values to frontend `.env.local`

## Database Setup

### MongoDB Local Setup

1. Start MongoDB service (if not running):
   ```cmd
   # Open Services.msc and start "MongoDB Server"
   # OR use command line:
   net start MongoDB
   ```

2. Verify MongoDB connection:
   ```cmd
   mongosh
   # Should connect to MongoDB shell
   # Type 'exit' to quit
   ```

### Initialize Database

```cmd
# Navigate to backend directory
cd backend

# Activate virtual environment
venv\Scripts\activate

# Set up tenant databases
python scripts/setup_tenant_dbs.py

# Seed dummy data
python scripts/seed_dummy_data.py --reset
```

## Running the Application

### Option A: Using Docker Compose (Recommended)

1. **Start Ollama (in separate terminal):**
   ```cmd
   ollama serve
   ```

2. **Start all services with Docker:**
   ```cmd
   # From project root directory
   docker-compose up -d
   
   # Check if services are running
   docker-compose ps
   ```

3. **Access the application:**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs
   - MongoDB: localhost:27017

### Option B: Manual Setup (Development)

#### Start Ollama Service
```cmd
# In a dedicated terminal window
ollama serve
# Keep this terminal open - Ollama must be running for AI features
```

#### Start Backend Server

```cmd
# In backend directory with activated virtual environment
cd backend
venv\Scripts\activate

# Start the development server
uvicorn app.main:app --reload --port 8000

# Server will be available at:
# - API: http://localhost:8000
# - Documentation: http://localhost:8000/docs
```

#### Start Frontend Server

```cmd
# In new command prompt, navigate to frontend directory
cd frontend

# Start the development server
npm start

# Application will be available at: http://localhost:3000
```

## Verification Steps

### 1. Test Backend API

```cmd
# Open browser or use curl
curl http://localhost:8000/health
# Should return: {"status": "healthy"}
```

### 2. Test Frontend Application

1. Open http://localhost:3000 in browser
2. You should see the Qualix login page
3. Try creating a new account or logging in

### 3. Test Database Connection

```cmd
# In backend directory with activated virtual environment
python verify_mongodb_integration.py
```

## Development Commands (Windows)

### Backend Commands

```cmd
# Activate virtual environment
cd backend
venv\Scripts\activate

# Install new dependencies
pip install package-name
pip freeze > requirements.txt

# Run tests
python run_tests.py all
python -m pytest -v

# Format code
python scripts/dev_helper.py format

# Start with debug logging
uvicorn app.main:app --reload --port 8000 --log-level debug
```

### Frontend Commands

```cmd
cd frontend

# Install new dependencies
npm install package-name

# Run tests
npm test

# Build for production
npm run build

# Serve production build
npm run serve
```

## Windows-Specific Troubleshooting

### Python Issues

**"Python not found" error:**
```cmd
# Add Python to PATH manually:
# 1. Open System Properties → Advanced → Environment Variables
# 2. Add Python installation path to PATH variable
# Example: C:\Users\YourName\AppData\Local\Programs\Python\Python311\
```

**Virtual environment activation fails:**
```cmd
# For PowerShell execution policy issues:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Alternative activation method:
python -m venv venv
venv\Scripts\python.exe -m pip install -r requirements.txt
venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

### Node.js Issues

**"npm not found" error:**
```cmd
# Restart command prompt after Node.js installation
# Or add Node.js to PATH manually
```

**Port already in use:**
```cmd
# Backend (change port)
uvicorn app.main:app --reload --port 8001

# Frontend (change port)
set PORT=3001 && npm start
```

### MongoDB Issues

**MongoDB connection failed:**
1. Verify MongoDB service is running:
   ```cmd
   net start MongoDB
   ```
2. Check MongoDB is listening on port 27017:
   ```cmd
   netstat -an | findstr :27017
   ```

**Permission denied errors:**
- Run command prompt as Administrator
- Ensure MongoDB data directory has proper permissions

### Docker Issues

**Docker Desktop not starting:**
1. Ensure virtualization is enabled in BIOS
2. Enable Hyper-V and WSL 2 features:
   ```cmd
   # Run as Administrator
   dism.exe /online /enable-feature /featurename:Microsoft-Windows-Subsystem-Linux /all /norestart
   dism.exe /online /enable-feature /featurename:VirtualMachinePlatform /all /norestart
   ```
3. Restart your computer

**Container build failures:**
```cmd
# Clear Docker cache and rebuild
docker system prune -a
docker-compose build --no-cache
docker-compose up
```

**Port conflicts:**
```cmd
# Check what's using ports
netstat -ano | findstr :8000
netstat -ano | findstr :3000
netstat -ano | findstr :27017

# Kill processes if needed
taskkill /PID <process_id> /F
```

### Ollama Issues

**Ollama not responding:**
1. Ensure Ollama service is running:
   ```cmd
   ollama serve
   ```
2. Test connection:
   ```cmd
   curl http://localhost:11434/api/version
   ```
3. If model download fails:
   ```cmd
   ollama pull llama2
   ```

### Firewall Issues

**Backend API not accessible:**
1. Allow Python through Windows Firewall
2. Allow Docker Desktop through Windows Firewall
3. Allow ports 8000, 3000, 11434, 27017 in firewall settings

**Frontend not loading:**
1. Allow Node.js through Windows Firewall
2. Allow port 3000 in firewall settings

### Path Issues

**Long path names in Windows:**
```cmd
# Enable long paths in Windows 10/11:
# 1. Open Group Policy Editor (gpedit.msc)
# 2. Navigate to: Computer Configuration → Administrative Templates → System → Filesystem
# 3. Enable "Enable Win32 long paths"
```

## Environment-Specific Notes

### Development vs Production

**Development Mode:**
- Use `DEVELOPMENT_MODE=true` in backend `.env`
- Use `REACT_APP_API_BASE_URL=http://localhost:8000` in frontend
- MongoDB runs locally

**Production Mode:**
- Set `DEVELOPMENT_MODE=false`
- Use production Firebase configuration
- Use MongoDB Atlas or production MongoDB instance

### Multi-Tenant Configuration

Qualix uses a database-per-tenant model. Each tenant gets:
- Own MongoDB database
- Tenant-specific subdomain (tenant1.qualix.com)
- Isolated data and users

For development, the default tenant slug is "demo".

## Next Steps

After successful setup:

1. **Create a Super Admin User:**
   ```cmd
   python scripts/set_user_claims.py set your-email@example.com super_admin demo
   ```

2. **Access the Application:**
   - Frontend: http://localhost:3000
   - Backend API Docs: http://localhost:8000/docs
   - Login with your Firebase account

3. **Create a New Tenant:**
   - Log in as super admin
   - Go to Admin Dashboard
   - Create new tenants with database provisioning

4. **Explore Features:**
   - Project management
   - User story creation
   - AI-powered test case generation
   - User approval workflows

## Getting Help

- **API Documentation:** http://localhost:8000/docs
- **Project README:** `README.md`
- **Backend Documentation:** `backend/docs/`
- **MongoDB Integration:** Run `python verify_mongodb_integration.py`

## Common Development Workflow

### Using Docker (Recommended for Windows)

```cmd
# Daily development routine with Docker:

# 1. Start Docker Desktop (ensure it's running)

# 2. Start Ollama in dedicated terminal
ollama serve

# 3. Start all services
docker-compose up -d

# 4. View logs (optional)
docker-compose logs -f

# 5. Access application at http://localhost:3000

# 6. Stop services when done
docker-compose down
```

### Manual Development (Alternative)

```cmd
# Daily development routine (manual):

# 1. Start Ollama service (terminal 1)
ollama serve

# 2. Start MongoDB (ensure service is running)
net start MongoDB

# 3. Activate backend environment (terminal 2)
cd backend
venv\Scripts\activate
uvicorn app.main:app --reload --port 8000

# 4. Start frontend (terminal 3)
cd frontend
npm start

# 5. Access application at http://localhost:3000
```

**Important:** Keep all terminal windows open while developing:
- Terminal 1: Ollama service
- Terminal 2: Backend server  
- Terminal 3: Frontend server

## Docker Commands for Development

```cmd
# Start services in background
docker-compose up -d

# View running containers
docker-compose ps

# View logs
docker-compose logs backend
docker-compose logs frontend

# Restart a specific service
docker-compose restart backend

# Stop all services
docker-compose down

# Rebuild and start (after code changes)
docker-compose up --build

# Access backend container shell
docker-compose exec backend bash
```
