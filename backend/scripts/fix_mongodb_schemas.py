#!/usr/bin/env python3
"""
Master script to fix all MongoDB schema issues.

This script executes all necessary steps to update schemas, indexes, and migrate data.
Run this script to fix all the schema mismatches identified in the analysis.
"""

import asyncio
import logging
import subprocess
import sys
import os
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def run_script(script_path):
    """Run a Python script and return success status."""
    try:
        logger.info(f"🚀 Running {script_path}...")
        result = subprocess.run([sys.executable, script_path], 
                              capture_output=True, text=True, check=True)
        
        # Print script output
        if result.stdout:
            for line in result.stdout.strip().split('\n'):
                logger.info(f"  {line}")
        
        logger.info(f"✅ {script_path} completed successfully")
        return True
        
    except subprocess.CalledProcessError as e:
        logger.error(f"❌ {script_path} failed with exit code {e.returncode}")
        if e.stdout:
            logger.error(f"STDOUT: {e.stdout}")
        if e.stderr:
            logger.error(f"STDERR: {e.stderr}")
        return False
    except Exception as e:
        logger.error(f"❌ Unexpected error running {script_path}: {e}")
        return False

def main():
    """Main function to execute all schema fixes."""
    logger.info("🎯 Starting MongoDB Schema Fix Process")
    logger.info("=" * 60)
    
    # Get the directory where this script is located
    script_dir = Path(__file__).parent
    
    # Define the scripts to run in order
    scripts = [
        {
            "name": "Schema Update",
            "path": script_dir / "update_collection_schemas.py",
            "description": "Update JSON schema validation for all collections"
        },
        {
            "name": "Data Migration", 
            "path": script_dir / "migrate_existing_data.py",
            "description": "Migrate existing data to match new schemas"
        },
        {
            "name": "Index Update",
            "path": script_dir / "update_collection_indexes.py", 
            "description": "Create optimized indexes for performance"
        }
    ]
    
    # Track results
    results = []
    
    # Execute each script
    for i, script in enumerate(scripts, 1):
        logger.info(f"\n📋 Step {i}/{len(scripts)}: {script['name']}")
        logger.info(f"📝 {script['description']}")
        logger.info("-" * 40)
        
        if not script["path"].exists():
            logger.error(f"❌ Script not found: {script['path']}")
            results.append(False)
            continue
        
        success = run_script(script["path"])
        results.append(success)
        
        if success:
            logger.info(f"✅ Step {i} completed successfully")
        else:
            logger.error(f"❌ Step {i} failed")
            logger.warning("⚠️ Continuing with remaining steps...")
    
    # Final summary
    logger.info("\n" + "=" * 60)
    logger.info("📊 MONGODB SCHEMA FIX SUMMARY")
    logger.info("=" * 60)
    
    successful_steps = sum(results)
    total_steps = len(results)
    
    for i, (script, success) in enumerate(zip(scripts, results), 1):
        status = "✅ SUCCESS" if success else "❌ FAILED"
        logger.info(f"Step {i}: {script['name']} - {status}")
    
    logger.info("-" * 40)
    logger.info(f"📈 Overall Success Rate: {successful_steps}/{total_steps} ({successful_steps/total_steps*100:.1f}%)")
    
    if successful_steps == total_steps:
        logger.info("🎉 ALL SCHEMA FIXES COMPLETED SUCCESSFULLY!")
        logger.info("✅ Your MongoDB schemas now match the code implementation")
        logger.info("✅ All indexes have been optimized for performance")
        logger.info("✅ Existing data has been migrated to new schema")
        return 0
    else:
        logger.warning(f"⚠️ {total_steps - successful_steps} steps failed")
        logger.warning("🔍 Please check the logs above for specific error details")
        logger.warning("🛠️ You may need to run individual scripts manually")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)