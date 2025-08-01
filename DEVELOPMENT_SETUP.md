# Qualix Development Setup Guide

This guide will help you set up and run the Qualix application locally with the new MongoDB + Firebase Auth architecture.

## Prerequisites

### Required Software
- **Node.js** (v16 or higher)
- **Python** (v3.9 or higher)
- **MongoDB** (v5.0 or higher)
- **Git**

### Installation Commands

#### macOS (using Homebrew)
```bash
# Install Node.js
brew install node

# Install Python
brew install python@3.9

# Install MongoDB
brew tap mongodb/brew
brew install mongodb-community

# Start MongoDB service
brew services start mongodb-community
```

#### Ubuntu/Debian
```bash
# Install Node.js
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt-get install -y nodejs

# Install Python
sudo apt-get install python3.9 python3.9-venv python3-pip

# Install MongoDB
wget -qO - https://www.mongodb.org/static/pgp/server-5.0.asc | sudo apt-key add -
echo "deb [ arch=amd64,arm64 ] https://repo.mongodb.org/apt/ubuntu focal/mongodb-org/5.0 multiverse" | sudo tee /etc/apt/sources.list.d/mongodb-org-5.0.list
sudo apt-get update
sudo apt-get install -y mongodb-org
sudo systemctl start mongod
sudo systemctl enable mongod
```

## Project Setup

### 1. Clone and Navigate to Project
```bash
git clone <your-repo-url>
cd Qualix
```

### 2. Backend Setup (Python + MongoDB)

#### Create Python Virtual Environment
```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

#### Install Python Dependencies
```bash
pip install -r requirements.txt
```

#### Verify MongoDB Connection
```bash
# Test MongoDB is running
mongosh --eval "db.adminCommand('ping')"
```

#### Seed Sample Data
```bash
# Run the MongoDB seeding script
python scripts/seed_mongodb_sample.py
```

Expected output:
```
🚀 Starting MongoDB sample data seeding...
✅ Connected to MongoDB at mongodb://localhost:27017
🧹 Cleared 0 documents from projects
🔧 Creating MongoDB indexes...
   ✅ Indexes created successfully
🌱 Seeding sample data...
   ✅ Created 6 projects
   ✅ Created 47 user stories
   ✅ Created 267 test cases
   ✅ Created 3 users
   ✅ Created 2 requests
   ✅ Created 19 sprint mappings
🎉 MongoDB sample data seeding completed successfully!
```

### 3. Frontend Setup (React + TypeScript)

#### Install Node.js Dependencies
```bash
cd ../frontend
npm install
```

#### Configure Environment Variables
Create a `.env` file in the `frontend` directory:
```bash
# Firebase Configuration (for authentication)
REACT_APP_FIREBASE_API_KEY=AIzaSyAy0KFmHrnCxalyZOrp7TqfG23nsED6-rU
REACT_APP_FIREBASE_AUTH_DOMAIN=qualix-app-54546.firebaseapp.com
REACT_APP_FIREBASE_PROJECT_ID=qualix-app-54546
REACT_APP_FIREBASE_STORAGE_BUCKET=qualix-app-54546.firebasestorage.app
REACT_APP_FIREBASE_MESSAGING_SENDER_ID=1073250873270
REACT_APP_FIREBASE_APP_ID=1:1073250873270:web:a0edd7ce39e67124119b17

# API Configuration
REACT_APP_API_BASE_URL=http://localhost:8000
```

## Running the Application

### 1. Start MongoDB (if not already running)
```bash
# macOS
brew services start mongodb-community

# Ubuntu/Linux
sudo systemctl start mongod

# Windows
net start MongoDB
```

### 2. Start Backend Server
```bash
cd backend
source venv/bin/activate  # Activate virtual environment
uvicorn app.main:app --reload --port 8000
```

Expected output:
```
INFO:     Will watch for changes in these directories: ['/path/to/Qualix/backend']
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [xxxxx] using WatchFiles
INFO:     Started server process [xxxxx]
INFO:     Waiting for application startup.
INFO:app.database.mongodb:✅ Connected to MongoDB at mongodb://localhost:27017
INFO:app.database.mongodb:✅ MongoDB indexes created successfully
INFO:app.main:🚀 Application startup complete
INFO:     Application startup complete.
```

### 3. Start Frontend Development Server
```bash
# Open a new terminal
cd frontend
npm start
```

Expected output:
```
Compiled successfully!

You can now view qualix-frontend in the browser.

  Local:            http://localhost:3000
  On Your Network:  http://192.168.x.x:3000

Note that the development build is not optimized.
To create a production build, use npm run build.
```

### 4. Access the Application
Open your browser and navigate to: **http://localhost:3000**

## API Endpoints Available

### Health Check
```bash
curl http://localhost:8000/health
```

### Dashboard Statistics
```bash
curl -H "Authorization: Bearer test-token" http://localhost:8000/api/v1/dashboard/stats
```

### Projects List
```bash
curl -H "Authorization: Bearer test-token" http://localhost:8000/api/v1/projects-simple/
```

### API Documentation
Visit: http://localhost:8000/docs

## Architecture Overview

### Current Setup
- **Frontend**: React + TypeScript (localhost:3000)
- **Backend**: FastAPI + Python (localhost:8000)
- **Database**: MongoDB (localhost:27017)
- **Authentication**: Firebase Auth (cloud service)

### Data Flow
```
Frontend (React) → Firebase Auth → Backend API → MongoDB
```

## Troubleshooting

### MongoDB Issues
```bash
# Check if MongoDB is running
brew services list | grep mongodb  # macOS
sudo systemctl status mongod       # Linux

# Connect to MongoDB shell
mongosh

# Check database contents
use qualix
db.projects.find().limit(5)
```

### Backend Issues
```bash
# Check Python virtual environment
which python  # Should point to venv/bin/python

# Check installed packages
pip list

# Check MongoDB connection
python -c "from pymongo import MongoClient; print(MongoClient().admin.command('ping'))"
```

### Frontend Issues
```bash
# Clear npm cache
npm cache clean --force

# Reinstall dependencies
rm -rf node_modules package-lock.json
npm install

# Check environment variables
cat .env
```

### Port Conflicts
```bash
# Check what's running on port 3000
lsof -i :3000

# Check what's running on port 8000
lsof -i :8000

# Kill process on specific port
kill -9 $(lsof -t -i:3000)
```

## Development Workflow

### Making Changes
1. **Backend changes**: Server auto-reloads with `--reload` flag
2. **Frontend changes**: React dev server auto-reloads
3. **Database changes**: Use MongoDB shell or scripts

### Adding Sample Data
```bash
# Re-run seeding script
cd backend
python scripts/seed_mongodb_sample.py
```

### Viewing Logs
- **Backend logs**: Visible in terminal running uvicorn
- **Frontend logs**: Browser developer console
- **MongoDB logs**: Check MongoDB log files

## Production Considerations

### Environment Variables
Create production `.env` files with:
- Secure MongoDB connection strings
- Production Firebase configuration
- Proper CORS settings
- SSL certificates

### Database Security
- Enable MongoDB authentication
- Use connection strings with credentials
- Set up proper database user roles

### Deployment
- Backend: Deploy to cloud service (AWS, GCP, Azure)
- Frontend: Build and deploy to CDN
- Database: Use MongoDB Atlas or self-hosted MongoDB

## Support

If you encounter issues:
1. Check the troubleshooting section above
2. Verify all prerequisites are installed
3. Ensure MongoDB is running and accessible
4. Check that all environment variables are set correctly
5. Review the console logs for specific error messages

## Quick Start Commands

```bash
# Complete setup from scratch
git clone <repo-url>
cd Qualix

# Backend setup
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python scripts/seed_mongodb_sample.py

# Frontend setup (new terminal)
cd frontend
npm install
npm start

# Start backend (new terminal)
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

Then open http://localhost:3000 in your browser!