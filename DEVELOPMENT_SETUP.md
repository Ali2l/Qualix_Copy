# Qualix Development Setup Guide

This document provides comprehensive instructions for setting up the development environment for the Qualix application. The guide covers prerequisites, installation steps, environment configuration for the multi-tenant architecture, and troubleshooting tips.

## System Requirements

- **Operating System**: Windows 10+, macOS 10.15+, or Ubuntu 20.04+
- **RAM**: 8GB minimum (16GB recommended)
- **Storage**: 1GB of free space
- **Internet Connection**: Required for package installation and Firebase/MongoDB access
- **MongoDB**: Local instance or MongoDB Atlas connection

## Installation Instructions

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/qualix.git
cd qualix
```

### 2. Set Up MongoDB

#### Option A: Local MongoDB Installation

**macOS (using Homebrew):**

```bash
# Install MongoDB
brew tap mongodb/brew
brew install mongodb-community

# Start MongoDB service
brew services start mongodb-community

# Verify MongoDB is running
mongosh --eval "db.adminCommand('ping')"
```

**Windows:**

1. Download and install MongoDB Community Server from the [official website](https://www.mongodb.com/try/download/community)
2. Follow the installation wizard instructions
3. Verify installation by running `mongosh` in Command Prompt

**Ubuntu:**

```bash
# Import the public key
wget -qO - https://www.mongodb.org/static/pgp/server-6.0.asc | sudo apt-key add -

# Create list file for MongoDB
echo "deb [ arch=amd64,arm64 ] https://repo.mongodb.org/apt/ubuntu focal/mongodb-org/6.0 multiverse" | sudo tee /etc/apt/sources.list.d/mongodb-org-6.0.list

# Update package list
sudo apt-get update

# Install MongoDB
sudo apt-get install -y mongodb-org

# Start MongoDB service
sudo systemctl start mongod

# Verify MongoDB is running
mongosh --eval "db.adminCommand('ping')"
```

#### Option B: MongoDB Atlas (Cloud)

1. Create an account on [MongoDB Atlas](https://www.mongodb.com/cloud/atlas)
2. Set up a new cluster (the free tier is sufficient for development)
3. Configure network access to allow connections from your IP address
4. Create a database user with appropriate permissions
5. Get your connection string (will be used in environment variables)

### 3. Set Up Python Environment (Backend)

#### Prerequisites

- **Python 3.11+**: Required for backend development

```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 4. Install Backend Dependencies

```bash
pip install -r requirements.txt
```

### 5. Set Up Frontend Environment

#### Frontend Prerequisites

- **Node.js 16+**: Required for frontend development

```bash
cd frontend
npm install
```

#### 5.3 Get Web App Configuration
1. In Firebase Console, go to Project Settings > Your Apps
2. Create a new web app if you don't have one
3. Register the app with a nickname
4. Copy the Firebase configuration object (you'll need this for frontend configuration)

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

### 1. Start MongoDB (if using local installation)

```bash
# On macOS (using Homebrew)
brew services start mongodb-community

# On Ubuntu
sudo systemctl start mongod

# On Windows
# MongoDB should be running as a service
```

### 2. Start the Backend Server

1. Navigate to the backend directory:

   ```bash
   cd backend
   ```

2. Activate the virtual environment:

   ```bash
   # On Windows
   .\venv\Scripts\activate

   # On macOS/Linux
   source venv/bin/activate
   ```

3. Start the development server:

   ```bash
   uvicorn app.main:app --reload --port 8000
   ```

4. The backend API will be available at:

   - API Endpoints: <http://localhost:8000>
   - Interactive API Documentation: <http://localhost:8000/docs>
   - ReDoc API Documentation: <http://localhost:8000/redoc>

### 3. (Optional) Start Ollama for LLM Features

If you want to use the AI test generation features with a local LLM:

1. Install Ollama from [ollama.ai](https://ollama.ai)
2. Pull the desired model:

   ```bash
   ollama pull llama2
   ```
3. Start the Ollama service (should run automatically after installation)

### 4. Start the Frontend Development Server

1. Navigate to the frontend directory:

   ```bash
   cd frontend
   ```

2. Start the development server:

   ```bash
   npm start
   ```

3. The frontend application will be available at <http://localhost:3000>

### 5. Multi-Tenant Development Setup

For local multi-tenant development, you'll need to configure your hosts file to use subdomains:

**Windows**:

1. Edit `C:\Windows\System32\drivers\etc\hosts` as Administrator
2. Add the following lines:

   ```text
   127.0.0.1 login.localhost
   127.0.0.1 tenant1.localhost
   127.0.0.1 tenant2.localhost
   ```

**macOS/Linux**:

1. Edit `/etc/hosts` with sudo privileges
2. Add the following lines:

   ```text
   127.0.0.1 login.localhost
   127.0.0.1 tenant1.localhost
   127.0.0.1 tenant2.localhost
   ```

This enables the multi-tenant architecture with:

- `login.localhost:3000` - Shared authentication portal
- `tenant1.localhost:3000` - Tenant 1 application
- `tenant2.localhost:3000` - Tenant 2 application

## Production Considerations

### Environment Variables

Create production `.env` files with:

- Secure MongoDB connection strings
- Production Firebase credentials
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

## Common Issues and Solutions

### Backend Issues

#### MongoDB Connection Errors

**Issue**: `MongoServerSelectionError: connection timeout`

**Solutions**:

1. Verify that MongoDB is running (`mongosh` should connect successfully)
2. Check your connection string in the `.env` file
3. For Atlas users, verify that your IP address is in the allowed list
4. Check that the MongoDB user has appropriate permissions

#### Firebase Configuration Errors

**Issue**: `FirebaseError: Failed to initialize Firebase Admin SDK`

**Solutions**:

1. Verify that your Firebase service account key is correct
2. Check that the `FIREBASE_PROJECT_ID` environment variable matches your Firebase project ID
3. Ensure the service account has the necessary permissions

## Quick Start Commands

```bash
# Complete setup from scratch
git clone <https://github.com/your-username/qualix.git>
cd qualix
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

Then open <http://localhost:3000> in your browser!
