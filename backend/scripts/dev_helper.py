#!/usr/bin/env python3
"""
Development helper script for common backend tasks.
Provides shortcuts for formatting, testing, and development setup.
"""

import argparse
import subprocess
import sys
from pathlib import Path


def run_command(command: str, description: str = None) -> bool:
    """Run a shell command and return success status."""
    if description:
        print(f"🔄 {description}...")
    
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        if result.stdout:
            print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error: {e}")
        if e.stderr:
            print(f"Error output: {e.stderr}")
        return False


def setup_dev_environment():
    """Set up development environment."""
    print("🚀 Setting up development environment...")
    
    commands = [
        ("python3 -m venv venv", "Creating virtual environment"),
        ("source venv/bin/activate && pip install --upgrade pip", "Upgrading pip"),
        ("source venv/bin/activate && pip install -r requirements.txt", "Installing dependencies"),
        ("source venv/bin/activate && pip install -r requirements-dev.txt", "Installing dev dependencies"),
    ]
    
    for command, description in commands:
        if not run_command(command, description):
            return False
    
    print("✅ Development environment setup complete!")
    print("\n📝 Next steps:")
    print("1. Activate virtual environment: source venv/bin/activate")
    print("2. Copy environment file: cp .env.example .env")
    print("3. Edit .env with your Firebase configuration")
    print("4. Start development server: uvicorn app.main:app --reload")
    return True


def format_code():
    """Format code using Black and isort."""
    print("🎨 Formatting code...")
    
    commands = [
        ("black app/", "Formatting with Black"),
        ("isort app/", "Sorting imports with isort"),
    ]
    
    success = True
    for command, description in commands:
        if not run_command(command, description):
            success = False
    
    if success:
        print("✅ Code formatting complete!")
    return success


def lint_code():
    """Lint code using flake8 and mypy."""
    print("🔍 Linting code...")
    
    commands = [
        ("flake8 app/ --max-line-length=88", "Linting with flake8"),
        ("mypy app/", "Type checking with mypy"),
    ]
    
    success = True
    for command, description in commands:
        if not run_command(command, description):
            success = False
    
    if success:
        print("✅ Code linting complete!")
    return success


def run_tests():
    """Run tests with coverage."""
    print("🧪 Running tests...")
    
    commands = [
        ("python -m pytest --cov=app --cov-report=term-missing", "Running tests with coverage"),
    ]
    
    success = True
    for command, description in commands:
        if not run_command(command, description):
            success = False
    
    if success:
        print("✅ Tests completed!")
    return success


def seed_database():
    """Seed the database with sample data."""
    print("🌱 Seeding database...")
    
    if run_command("python scripts/quick_seed.py", "Seeding database"):
        print("✅ Database seeding complete!")
        return True
    return False


def start_server():
    """Start the development server."""
    print("🚀 Starting development server...")
    print("Server will be available at: http://localhost:8000")
    print("API documentation: http://localhost:8000/docs")
    print("Press Ctrl+C to stop the server")
    
    try:
        subprocess.run("uvicorn app.main:app --reload --port 8000", shell=True, check=True)
    except KeyboardInterrupt:
        print("\n👋 Server stopped")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error starting server: {e}")
        return False
    return True


def check_setup():
    """Check if development environment is properly set up."""
    print("🔍 Checking development setup...")
    
    checks = [
        ("python --version", "Python version"),
        ("pip --version", "Pip version"),
        ("which python", "Python location"),
        ("pip list | grep fastapi", "FastAPI installation"),
        ("pip list | grep firebase-admin", "Firebase Admin SDK"),
    ]
    
    all_good = True
    for command, description in checks:
        print(f"\n📋 {description}:")
        if not run_command(command):
            all_good = False
    
    # Check environment file
    env_file = Path(".env")
    if env_file.exists():
        print("\n✅ Environment file (.env) exists")
    else:
        print("\n⚠️  Environment file (.env) not found")
        print("   Copy .env.example to .env and configure it")
        all_good = False
    
    if all_good:
        print("\n✅ Development setup looks good!")
    else:
        print("\n⚠️  Some issues found. Please fix them before continuing.")
    
    return all_good


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Development helper for Qualix backend")
    parser.add_argument(
        "command",
        choices=["setup", "format", "lint", "test", "seed", "start", "check", "all"],
        help="Command to run"
    )
    
    args = parser.parse_args()
    
    # Change to backend directory if not already there
    backend_dir = Path(__file__).parent.parent
    if Path.cwd() != backend_dir:
        print(f"📁 Changing to backend directory: {backend_dir}")
        import os
        os.chdir(backend_dir)
    
    success = True
    
    if args.command == "setup":
        success = setup_dev_environment()
    elif args.command == "format":
        success = format_code()
    elif args.command == "lint":
        success = lint_code()
    elif args.command == "test":
        success = run_tests()
    elif args.command == "seed":
        success = seed_database()
    elif args.command == "start":
        success = start_server()
    elif args.command == "check":
        success = check_setup()
    elif args.command == "all":
        print("🔄 Running all development tasks...")
        tasks = [
            ("format", format_code),
            ("lint", lint_code),
            ("test", run_tests),
        ]
        
        for task_name, task_func in tasks:
            print(f"\n{'='*50}")
            print(f"Running: {task_name}")
            print('='*50)
            if not task_func():
                success = False
                break
        
        if success:
            print("\n🎉 All tasks completed successfully!")
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()