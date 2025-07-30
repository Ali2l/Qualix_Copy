#!/usr/bin/env python3
"""
Test runner script for project CRUD API tests.

This script provides various test running options including:
- Unit tests only
- Integration tests only
- All tests
- Coverage reporting
- Performance tests
- Emulator-dependent tests
"""

import os
import sys
import subprocess
import argparse
from pathlib import Path


class TestRunner:
    """Test runner with various execution options."""
    
    def __init__(self):
        """Initialize the test runner."""
        self.project_root = Path(__file__).parent
        self.tests_dir = self.project_root / "tests"
    
    def run_unit_tests(self, verbose: bool = False, coverage: bool = False) -> int:
        """Run unit tests only."""
        cmd = ["python", "-m", "pytest", "-m", "unit"]
        
        if verbose:
            cmd.append("-v")
        
        if coverage:
            cmd.extend(["--cov=app", "--cov-report=html", "--cov-report=term-missing"])
        
        cmd.append(str(self.tests_dir))
        
        print("Running unit tests...")
        return subprocess.run(cmd, cwd=self.project_root).returncode
    
    def run_integration_tests(self, verbose: bool = False) -> int:
        """Run integration tests only."""
        cmd = ["python", "-m", "pytest", "-m", "integration"]
        
        if verbose:
            cmd.append("-v")
        
        cmd.append(str(self.tests_dir))
        
        print("Running integration tests...")
        return subprocess.run(cmd, cwd=self.project_root).returncode
    
    def run_all_tests(self, verbose: bool = False, coverage: bool = False) -> int:
        """Run all tests."""
        cmd = ["python", "-m", "pytest"]
        
        if verbose:
            cmd.append("-v")
        
        if coverage:
            cmd.extend(["--cov=app", "--cov-report=html", "--cov-report=term-missing"])
        
        cmd.append(str(self.tests_dir))
        
        print("Running all tests...")
        return subprocess.run(cmd, cwd=self.project_root).returncode
    
    def run_emulator_tests(self, verbose: bool = False) -> int:
        """Run tests that require Firestore emulator."""
        if not self._check_emulator():
            print("Error: Firestore emulator is not running.")
            print("Start it with: firebase emulators:start --only firestore")
            return 1
        
        cmd = ["python", "-m", "pytest", "-m", "requires_emulator"]
        
        if verbose:
            cmd.append("-v")
        
        cmd.append(str(self.tests_dir))
        
        print("Running emulator-dependent tests...")
        return subprocess.run(cmd, cwd=self.project_root).returncode
    
    def run_performance_tests(self, verbose: bool = False) -> int:
        """Run performance tests."""
        cmd = ["python", "-m", "pytest", "-m", "performance"]
        
        if verbose:
            cmd.append("-v")
        
        cmd.append(str(self.tests_dir))
        
        print("Running performance tests...")
        return subprocess.run(cmd, cwd=self.project_root).returncode
    
    def run_specific_test(self, test_path: str, verbose: bool = False) -> int:
        """Run a specific test file or test function."""
        cmd = ["python", "-m", "pytest"]
        
        if verbose:
            cmd.append("-v")
        
        cmd.append(test_path)
        
        print(f"Running specific test: {test_path}")
        return subprocess.run(cmd, cwd=self.project_root).returncode
    
    def run_with_filter(self, filter_expr: str, verbose: bool = False) -> int:
        """Run tests matching a filter expression."""
        cmd = ["python", "-m", "pytest", "-k", filter_expr]
        
        if verbose:
            cmd.append("-v")
        
        cmd.append(str(self.tests_dir))
        
        print(f"Running tests matching filter: {filter_expr}")
        return subprocess.run(cmd, cwd=self.project_root).returncode
    
    def generate_coverage_report(self) -> int:
        """Generate detailed coverage report."""
        cmd = [
            "python", "-m", "pytest",
            "--cov=app",
            "--cov-report=html",
            "--cov-report=term-missing",
            "--cov-report=xml",
            str(self.tests_dir)
        ]
        
        print("Generating coverage report...")
        result = subprocess.run(cmd, cwd=self.project_root).returncode
        
        if result == 0:
            print("Coverage report generated in htmlcov/index.html")
        
        return result
    
    def lint_tests(self) -> int:
        """Run linting on test files."""
        cmd = ["python", "-m", "flake8", str(self.tests_dir)]
        
        print("Linting test files...")
        return subprocess.run(cmd, cwd=self.project_root).returncode
    
    def _check_emulator(self) -> bool:
        """Check if Firestore emulator is running."""
        import socket
        
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex(('localhost', 8080))
            sock.close()
            return result == 0
        except Exception:
            return False
    
    def list_tests(self) -> int:
        """List all available tests."""
        cmd = ["python", "-m", "pytest", "--collect-only", "-q", str(self.tests_dir)]
        
        print("Available tests:")
        return subprocess.run(cmd, cwd=self.project_root).returncode
    
    def run_failed_tests(self, verbose: bool = False) -> int:
        """Re-run only failed tests from last run."""
        cmd = ["python", "-m", "pytest", "--lf"]
        
        if verbose:
            cmd.append("-v")
        
        cmd.append(str(self.tests_dir))
        
        print("Re-running failed tests...")
        return subprocess.run(cmd, cwd=self.project_root).returncode


def main():
    """Main entry point for the test runner."""
    parser = argparse.ArgumentParser(description="Test runner for project CRUD API")
    
    parser.add_argument(
        "command",
        choices=[
            "unit", "integration", "all", "emulator", "performance",
            "coverage", "lint", "list", "failed", "specific", "filter"
        ],
        help="Test command to run"
    )
    
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Verbose output"
    )
    
    parser.add_argument(
        "--coverage",
        action="store_true",
        help="Generate coverage report (for unit/all tests)"
    )
    
    parser.add_argument(
        "--test-path",
        help="Specific test path (for specific command)"
    )
    
    parser.add_argument(
        "--filter",
        help="Filter expression (for filter command)"
    )
    
    args = parser.parse_args()
    
    runner = TestRunner()
    
    try:
        if args.command == "unit":
            return runner.run_unit_tests(args.verbose, args.coverage)
        elif args.command == "integration":
            return runner.run_integration_tests(args.verbose)
        elif args.command == "all":
            return runner.run_all_tests(args.verbose, args.coverage)
        elif args.command == "emulator":
            return runner.run_emulator_tests(args.verbose)
        elif args.command == "performance":
            return runner.run_performance_tests(args.verbose)
        elif args.command == "coverage":
            return runner.generate_coverage_report()
        elif args.command == "lint":
            return runner.lint_tests()
        elif args.command == "list":
            return runner.list_tests()
        elif args.command == "failed":
            return runner.run_failed_tests(args.verbose)
        elif args.command == "specific":
            if not args.test_path:
                print("Error: --test-path is required for specific command")
                return 1
            return runner.run_specific_test(args.test_path, args.verbose)
        elif args.command == "filter":
            if not args.filter:
                print("Error: --filter is required for filter command")
                return 1
            return runner.run_with_filter(args.filter, args.verbose)
        else:
            print(f"Unknown command: {args.command}")
            return 1
    
    except KeyboardInterrupt:
        print("\nTest run interrupted by user")
        return 130
    except Exception as e:
        print(f"Error running tests: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())