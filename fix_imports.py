#!/usr/bin/env python3
"""
Fix absolute imports in the backend codebase.
"""

import os
import re

def fix_imports_in_file(file_path):
    """Fix absolute imports in a single file."""
    try:
        with open(file_path, 'r') as f:
            content = f.read()
        
        original_content = content
        
        # Fix imports based on file location
        if '/services/' in file_path:
            # For services, replace app.db with ..db
            content = re.sub(r'from app\.db\.', 'from ..db.', content)
            content = re.sub(r'from app\.services\.', 'from .', content)
        elif '/middleware/' in file_path:
            # For middleware, replace app.db with ..db and app.services with ..services
            content = re.sub(r'from app\.db\.', 'from ..db.', content)
            content = re.sub(r'from app\.services\.', 'from ..services.', content)
            content = re.sub(r'from app\.utils\.', 'from ..utils.', content)
        elif '/routes/' in file_path:
            # For routes, replace app.db with ..db
            content = re.sub(r'from app\.db\.', 'from ..db.', content)
            content = re.sub(r'from app\.database\.', 'from ..database.', content)
        
        # Write back if changed
        if content != original_content:
            with open(file_path, 'w') as f:
                f.write(content)
            print(f"Fixed imports in {file_path}")
            return True
        return False
        
    except Exception as e:
        print(f"Error processing {file_path}: {e}")
        return False

def main():
    """Main function to fix all imports."""
    backend_dir = "backend/app"
    fixed_count = 0
    
    for root, dirs, files in os.walk(backend_dir):
        for file in files:
            if file.endswith('.py'):
                file_path = os.path.join(root, file)
                if fix_imports_in_file(file_path):
                    fixed_count += 1
    
    print(f"Fixed imports in {fixed_count} files")

if __name__ == "__main__":
    main()